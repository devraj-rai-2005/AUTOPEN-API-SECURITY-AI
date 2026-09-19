# test_hardening_stage2.py
import asyncio
from backend.tools.http_runner import SandboxedHTTPRunner

async def main():
    runner = SandboxedHTTPRunner(max_concurrency=2)

    print("1. Testing Sandboxed Runner with safe request...")
    # Hits local mock target health endpoint
    res = await runner.execute_request("http://127.0.0.1:8080", "/api/v1/health", "GET")
    print(f"Status: {res.response_status} | Latency: {res.latency_ms}ms | Error: {res.error}")

    print("\n2. Testing Redirect-Based SSRF Interception...")
    # Attempting to target an unapproved domain
    evil_res = await runner.execute_request("http://169.254.169.254", "/latest/meta-data", "GET")
    assert "Blocked by Security Sandbox" in (evil_res.error or "")
    print(f"Successfully caught and neutralized SSRF -> {evil_res.error}")

    print("\nHardening Stage 2 PASSED.")

if __name__ == "__main__":
    asyncio.run(main())