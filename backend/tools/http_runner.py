# backend/tools/http_runner.py
import asyncio
import json
import random
import time
from typing import Any, Dict, Optional
from urllib.parse import urljoin
import httpx
from pydantic import BaseModel
from backend.core.config import settings
from backend.core.logging import logger
from backend.core.security import validate_target_url
from backend.tools.rate_limiter import TokenBucketRateLimiter


class ExecutionResult(BaseModel):
    endpoint: str
    method: str
    request_headers: Dict[str, str]
    request_payload: Optional[str]
    response_status: int
    response_headers: Dict[str, str]
    response_body: str
    latency_ms: float
    error: Optional[str] = None
    redirect_chain: list[str] = []


class SandboxedHTTPRunner:
    """
    Hardened HTTP execution engine with:
    - Token-bucket rate limiting
    - Concurrency semaphore capping
    - Anti-SSRF manual redirect tracking
    - Exponential backoff retry loop
    """

    def __init__(self, max_concurrency: int = 5, max_retries: int = 3):
        self.rate_limiter = TokenBucketRateLimiter(rate=settings.MAX_REQUESTS_PER_SECOND)
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.max_retries = max_retries
        self.max_redirect_hops = 3

    async def execute_request(
        self,
        base_url: str,
        path: str,
        method: str,
        headers: Optional[Dict[str, str]] = None,
        query_params: Optional[Dict[str, Any]] = None,
        json_body: Optional[Any] = None,
    ) -> ExecutionResult:
        method = method.upper()
        clean_base = base_url.rstrip("/")
        clean_path = ("/" + path.lstrip("/")) if not path.startswith("http") else path
        current_url = clean_path if path.startswith("http") else f"{clean_base}{clean_path}"

        # Sanitize headers to prevent httpx 'Illegal header value' errors
        sanitized_headers = {}
        if headers:
            for k, v in headers.items():
                if v is None:
                    continue
                v_str = str(v).strip()
                # Drop empty or malformed token strings that trigger invalid header exceptions
                if k.lower() == "authorization" and v_str.lower() in ["bearer", "bearer null", "bearer undefined", ""]:
                    continue
                if v_str:
                    sanitized_headers[str(k).strip()] = v_str

        req_headers = sanitized_headers
        if "User-Agent" not in req_headers:
            req_headers["User-Agent"] = "Autonomous-API-Security-Bot/1.0"

        payload_str = json.dumps(json_body) if json_body is not None else None
        redirect_history: list[str] = []

        async with self.semaphore:
            for attempt in range(1, self.max_retries + 1):
                start_time = time.monotonic()
                try:
                    # Hop-by-hop execution to prevent redirect-based SSRF
                    hop_count = 0
                    active_url = current_url

                    while hop_count <= self.max_redirect_hops:
                        # 1. Enforce strict Anti-SSRF and whitelist checks on EVERY hop
                        validate_target_url(active_url)

                        # 2. Acquire rate limit token
                        await self.rate_limiter.acquire()

                        async with httpx.AsyncClient(
                            timeout=settings.REQUEST_TIMEOUT_SECONDS,
                            verify=False,
                            follow_redirects=False,  # CRITICAL: Manual redirect inspection
                        ) as client:
                            resp = await client.request(
                                method=method,
                                url=active_url,
                                headers=req_headers,
                                params=query_params if hop_count == 0 else None,
                                content=payload_str if hop_count == 0 else None,
                            )

                            # Handle Redirects manually
                            if resp.is_redirect and "location" in resp.headers:
                                next_url = urljoin(active_url, resp.headers["location"])
                                redirect_history.append(f"{resp.status_code} -> {next_url}")
                                active_url = next_url
                                hop_count += 1
                                continue

                            latency = round((time.monotonic() - start_time) * 1000, 2)
                            resp_headers = {k: v for k, v in resp.headers.items()}

                            # Check for transient server errors that merit retry
                            if resp.status_code in [502, 503, 504] and attempt < self.max_retries:
                                backoff = (2 ** attempt) * 0.5 + random.uniform(0.1, 0.4)
                                logger.warning(
                                    f"Target returned {resp.status_code} on {active_url}. "
                                    f"Retrying ({attempt}/{self.max_retries}) in {backoff:.2f}s..."
                                )
                                await asyncio.sleep(backoff)
                                break  # Break inner loop to trigger retry

                            return ExecutionResult(
                                endpoint=path,
                                method=method,
                                request_headers=req_headers,
                                request_payload=payload_str,
                                response_status=resp.status_code,
                                response_headers=resp_headers,
                                response_body=resp.text[:10000],
                                latency_ms=latency,
                                redirect_chain=redirect_history,
                            )

                except (httpx.RequestError, httpx.TimeoutException) as net_err:
                    if attempt < self.max_retries:
                        backoff = (2 ** attempt) * 0.5 + random.uniform(0.1, 0.4)
                        logger.warning(
                            f"Network error '{net_err}' contacting {current_url}. "
                            f"Retrying ({attempt}/{self.max_retries}) in {backoff:.2f}s..."
                        )
                        await asyncio.sleep(backoff)
                        continue

                    latency = round((time.monotonic() - start_time) * 1000, 2)
                    return ExecutionResult(
                        endpoint=path,
                        method=method,
                        request_headers=req_headers,
                        request_payload=payload_str,
                        response_status=0,
                        response_headers={},
                        response_body="",
                        latency_ms=latency,
                        error=f"Persistent Network Failure after {self.max_retries} attempts: {str(net_err)}",
                        redirect_chain=redirect_history,
                    )
                except PermissionError as perm_err:
                    # Security violation caught during redirect hop or initial request
                    latency = round((time.monotonic() - start_time) * 1000, 2)
                    return ExecutionResult(
                        endpoint=path,
                        method=method,
                        request_headers=req_headers,
                        request_payload=payload_str,
                        response_status=0,
                        response_headers={},
                        response_body="",
                        latency_ms=latency,
                        error=f"Blocked by Security Sandbox: {str(perm_err)}",
                        redirect_chain=redirect_history,
                    )

            # Fallback if all retries exhausted without returning
            return ExecutionResult(
                endpoint=path,
                method=method,
                request_headers=req_headers,
                request_payload=payload_str,
                response_status=0,
                response_headers={},
                response_body="",
                latency_ms=0.0,
                error="Max retries exhausted due to upstream unresponsiveness.",
                redirect_chain=redirect_history,
            )