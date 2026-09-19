# backend/orchestration/scan_runner.py

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Callable, Coroutine, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.agents.recon_agent import ReconAgent
from backend.agents.exploit_agent import ExploitAgent
from backend.agents.critic_agent import CriticAgent
from backend.agents.remediation_agent import RemediationAgent
from backend.core.integrity import EvidenceIntegrityEngine
from backend.database.models import (
    Finding,
    HTTPTrace,
    Scan,
    ScanStatus,
    SeverityLevel,
)
from backend.memory.vector_store import VulnerabilityVectorStore
from backend.orchestration.scan_registry import ScanTaskRegistry
from backend.orchestration.state_machine import ScanStateMachine
from backend.schemas.events import AgentEvent
from backend.tools.http_runner import SandboxedHTTPRunner
from backend.tools.spec_parser import OpenAPISpecParser


logger = logging.getLogger(__name__)

EventCallback = Callable[[AgentEvent], Coroutine[Any, Any, None]]


class ScanOrchestrator:
    """Executes closed-loop multi-agent penetration testing on target APIs."""

    def __init__(
        self,
        db: AsyncSession,
        event_broadcaster: Optional[EventCallback] = None,
    ):
        self.db = db
        self.broadcaster = event_broadcaster

        self.recon_agent = ReconAgent()
        self.exploit_agent = ExploitAgent()
        self.critic_agent = CriticAgent()
        self.remediation_agent = RemediationAgent()

        self.http_runner = SandboxedHTTPRunner()
        self.vector_store = VulnerabilityVectorStore()

    async def _emit(self, event: AgentEvent):
        """Broadcast an agent event when a broadcaster is configured."""
        if self.broadcaster:
            await self.broadcaster(event)

    async def run_scan(
        self,
        scan_id: str,
        auth_headers: Optional[Dict[str, str]] = None,
    ):
        auth_context = auth_headers or {}
        scan = None

        # ---------------------------------------------------------
        # 1. Register current task for external cancellation
        # ---------------------------------------------------------
        ScanTaskRegistry.register(
            scan_id,
            asyncio.current_task(),
        )

        try:
            # -----------------------------------------------------
            # 2. Fetch Scan Record
            # -----------------------------------------------------
            scan = await self.db.get(Scan, scan_id)

            if not scan:
                raise ValueError(f"Scan {scan_id} not found.")

            # -----------------------------------------------------
            # 3. Ingest and Parse OpenAPI Specification
            # -----------------------------------------------------
            await self._emit(
                AgentEvent(
                    event_type="RECON",
                    agent_name="ReconAgent",
                    scan_id=scan_id,
                    message=(
                        "Parsing OpenAPI schema and analyzing attack surface..."
                    ),
                )
            )

            spec_dict = await OpenAPISpecParser.load_spec(
                scan.spec_source
            )

            endpoints = OpenAPISpecParser.extract_endpoints(
                spec_dict
            )

            if not endpoints:
                scan.status = ScanStatus.FAILED
                scan.summary = (
                    "No endpoints discovered in the supplied specification."
                )

                await self.db.commit()
                return

            # -----------------------------------------------------
            # 4. Initialize Deterministic State Machine
            # -----------------------------------------------------
            state = ScanStateMachine(
                scan_id=scan_id,
                endpoints=endpoints,
            )

            state.start_testing()

            scan.status = ScanStatus.RUNNING

            await self.db.commit()

            # -----------------------------------------------------
            # 5. Deterministic Endpoint Execution Loop
            # -----------------------------------------------------
            while not state.is_finished:

                # -------------------------------------------------
                # Cooperative Cancellation Check
                # -------------------------------------------------
                if ScanTaskRegistry.is_cancelled(scan_id):
                    scan.status = ScanStatus.CANCELLED
                    scan.summary = (
                        "Scan execution terminated cooperatively "
                        "by user request."
                    )

                    await self.db.commit()

                    await self._emit(
                        AgentEvent(
                            event_type="CANCELLED",
                            agent_name="Orchestrator",
                            scan_id=scan_id,
                            message=scan.summary,
                        )
                    )

                    return

                endpoint = state.get_next_endpoint()

                if not endpoint:
                    break

                ep_str = f"{endpoint.method} {endpoint.path}"

                await self._emit(
                    AgentEvent(
                        event_type="RECON",
                        agent_name="ReconAgent",
                        scan_id=scan_id,
                        endpoint=ep_str,
                        message=(
                            f"Evaluating threat vectors for {ep_str}"
                        ),
                    )
                )

                # -------------------------------------------------
                # Step A: Recon
                # -------------------------------------------------
                recon_analysis = (
                    await self.recon_agent.analyze_endpoint(
                        endpoint
                    )
                )

                threat_vectors: List[str] = recon_analysis.get(
                    "threat_vectors",
                    ["API1:2023 - BOLA"],
                )

                # -------------------------------------------------
                # Step B: RAG Security Memory
                # -------------------------------------------------
                relevant_tactics = (
                    await self.vector_store.search_relevant_attacks(
                        endpoint_context=(
                            f"{endpoint.method} "
                            f"{endpoint.path} "
                            f"{recon_analysis.get('reasoning', '')}"
                        ),
                        limit=2,
                    )
                )

                # Prevent unused-variable warnings while keeping
                # retrieved security context available for future
                # orchestration extensions.
                _ = relevant_tactics

                # -------------------------------------------------
                # Step C: Test Top Threat Vectors
                # -------------------------------------------------
                for threat in threat_vectors[:2]:

                    # ---------------------------------------------
                    # Mid-loop Cancellation Check
                    # ---------------------------------------------
                    if ScanTaskRegistry.is_cancelled(scan_id):
                        scan.status = ScanStatus.CANCELLED
                        scan.summary = (
                            "Scan execution terminated cooperatively "
                            "by user request."
                        )

                        await self.db.commit()

                        await self._emit(
                            AgentEvent(
                                event_type="CANCELLED",
                                agent_name="Orchestrator",
                                scan_id=scan_id,
                                endpoint=ep_str,
                                message=scan.summary,
                            )
                        )

                        return

                    await self._emit(
                        AgentEvent(
                            event_type="EXPLOIT",
                            agent_name="ExploitAgent",
                            scan_id=scan_id,
                            endpoint=ep_str,
                            message=(
                                f"Formulating payload for {threat} "
                                "using retrieved threat context..."
                            ),
                        )
                    )

                    # ---------------------------------------------
                    # Craft Exploit Plan
                    # ---------------------------------------------
                    exploit_plan = (
                        await self.exploit_agent.craft_payload(
                            endpoint_info={
                                "endpoint": endpoint.path,
                                "method": endpoint.method,
                            },
                            threat_vector=threat,
                            auth_context=auth_context,
                        )
                    )

                    # ---------------------------------------------
                    # Step D: Sandboxed HTTP Execution
                    # ---------------------------------------------
                    exec_headers = {
                        **auth_context,
                        **exploit_plan.get("headers", {}),
                    }

                    target_path = exploit_plan.get(
                        "path_override",
                        endpoint.path,
                    )

                    trace_result = (
                        await self.http_runner.execute_request(
                            base_url=scan.target_url,
                            path=target_path,
                            method=exploit_plan.get(
                                "method",
                                endpoint.method,
                            ),
                            headers=exec_headers,
                            query_params=exploit_plan.get(
                                "query_params"
                            ),
                            json_body=exploit_plan.get(
                                "json_body"
                            ),
                        )
                    )

                    # ---------------------------------------------
                    # Persist HTTP Trace
                    # ---------------------------------------------
                    http_trace = HTTPTrace(
                        scan_id=scan_id,
                        endpoint=trace_result.endpoint,
                        method=trace_result.method,
                        request_headers=str(
                            trace_result.request_headers
                        ),
                        request_payload=(
                            trace_result.request_payload
                        ),
                        response_status=(
                            trace_result.response_status
                        ),
                        response_headers=str(
                            trace_result.response_headers
                        ),
                        response_body=(
                            trace_result.response_body
                        ),
                        latency_ms=trace_result.latency_ms,
                    )

                    self.db.add(http_trace)

                    await self.db.flush()

                    # ---------------------------------------------
                    # Step E: Critic Verification
                    # ---------------------------------------------
                    await self._emit(
                        AgentEvent(
                            event_type="CRITIC",
                            agent_name="CriticAgent",
                            scan_id=scan_id,
                            endpoint=ep_str,
                            message=(
                                "Verifying target response "
                                f"(Status {trace_result.response_status}) "
                                "for true exploitability..."
                            ),
                        )
                    )

                    verdict = (
                        await self.critic_agent.evaluate_response(
                            hypothesis=exploit_plan.get(
                                "hypothesis",
                                "Unauthorized access disclosure",
                            ),
                            threat_vector=threat,
                            execution_result=trace_result,
                        )
                    )

                    # ---------------------------------------------
                    # Step F: Confirmed Vulnerability
                    # ---------------------------------------------
                    if verdict.get("is_vulnerable", False):

                        # -----------------------------------------
                        # Generate Deterministic Finding Fingerprint
                        # -----------------------------------------
                        fingerprint = (
                            EvidenceIntegrityEngine
                            .generate_finding_fingerprint(
                                endpoint=endpoint.path,
                                method=endpoint.method,
                                owasp_category=threat,
                            )
                        )

                        # -----------------------------------------
                        # Deduplicate Findings
                        # -----------------------------------------
                        existing = await self.db.execute(
                            select(Finding).where(
                                Finding.scan_id == scan_id,
                                Finding.fingerprint == fingerprint,
                            )
                        )

                        if existing.scalar_one_or_none():
                            logger.info(
                                "Duplicate finding suppressed: "
                                f"{threat} on {endpoint.path}"
                            )
                            continue

                        # -----------------------------------------
                        # Generate Evidence Integrity Hash
                        # -----------------------------------------
                        evidence_hash = (
                            EvidenceIntegrityEngine
                            .generate_evidence_hash(
                                endpoint=trace_result.endpoint,
                                method=trace_result.method,
                                request_headers=str(
                                    trace_result.request_headers
                                ),
                                request_payload=(
                                    trace_result.request_payload
                                ),
                                response_status=(
                                    trace_result.response_status
                                ),
                                response_body=(
                                    trace_result.response_body
                                ),
                            )
                        )

                        await self._emit(
                            AgentEvent(
                                event_type="REMEDIATION",
                                agent_name="RemediationAgent",
                                scan_id=scan_id,
                                endpoint=ep_str,
                                message=(
                                    f"True positive confirmed: {threat}. "
                                    "Computing CVSS vector and patch..."
                                ),
                            )
                        )

                        # -----------------------------------------
                        # Generate Remediation
                        # -----------------------------------------
                        rem_report = (
                            await self.remediation_agent
                            .generate_remediation(
                                endpoint=endpoint.path,
                                method=endpoint.method,
                                owasp_category=threat,
                                verdict=verdict,
                                trace=trace_result,
                            )
                        )

                        severity_str = (
                            rem_report.get(
                                "severity",
                                verdict.get(
                                    "severity_candidate",
                                    "MEDIUM",
                                ),
                            )
                            .upper()
                        )

                        severity_enum = getattr(
                            SeverityLevel,
                            severity_str,
                            SeverityLevel.MEDIUM,
                        )

                        # -----------------------------------------
                        # Create Finding
                        # -----------------------------------------
                        finding = Finding(
                            scan_id=scan_id,
                            endpoint=endpoint.path,
                            http_method=endpoint.method,
                            owasp_category=threat,
                            severity=severity_enum,
                            cvss_score=float(
                                rem_report.get(
                                    "cvss_score",
                                    5.0,
                                )
                            ),
                            cvss_vector=rem_report.get(
                                "cvss_vector"
                            ),
                            title=rem_report.get(
                                "title",
                                f"Vulnerability in {endpoint.path}",
                            ),
                            description=rem_report.get(
                                "description",
                                "Vulnerability detected.",
                            ),
                            reproduction_curl=rem_report.get(
                                "reproduction_curl",
                                "N/A",
                            ),
                            remediation_advice=rem_report.get(
                                "remediation_advice",
                                "N/A",
                            ),
                            remediation_code=rem_report.get(
                                "remediation_code"
                            ),
                            fingerprint=fingerprint,
                            evidence_hash=evidence_hash,
                        )

                        self.db.add(finding)

                        await self.db.flush()

                        http_trace.finding_id = finding.id

                        # IMPORTANT:
                        # Record only after the finding has actually
                        # been created and persisted.
                        state.record_finding()

                # -------------------------------------------------
                # Endpoint Completed
                # -------------------------------------------------
                state.endpoint_completed()

            # -----------------------------------------------------
            # 6. Finalize Scan Successfully
            # -----------------------------------------------------
            state.complete()

            scan.status = ScanStatus.COMPLETED
            scan.completed_at = datetime.now(timezone.utc)

            scan.summary = (
                f"Scan finished. "
                f"Audited {state.tested_endpoints_count} endpoints. "
                f"Confirmed "
                f"{state.confirmed_vulnerabilities_count} "
                f"true positive vulnerabilities."
            )

            await self.db.commit()

            await self._emit(
                AgentEvent(
                    event_type="COMPLETED",
                    agent_name="Orchestrator",
                    scan_id=scan_id,
                    message=scan.summary,
                )
            )

        # =========================================================
        # EXPLICIT CANCELLATION HANDLING
        # =========================================================
        except asyncio.CancelledError:
            logger.info(
                f"Scan {scan_id} received cancellation signal."
            )

            try:
                # Clear any partially pending transaction.
                await self.db.rollback()

                # Reload scan if necessary.
                if scan is None:
                    scan = await self.db.get(
                        Scan,
                        scan_id,
                    )

                if scan:
                    scan.status = ScanStatus.CANCELLED
                    scan.summary = (
                        "Scan execution cancelled by user request."
                    )

                    await self.db.commit()

                    await self._emit(
                        AgentEvent(
                            event_type="CANCELLED",
                            agent_name="Orchestrator",
                            scan_id=scan_id,
                            message=scan.summary,
                        )
                    )

            except Exception as cleanup_exc:
                logger.error(
                    "Failed to persist cancellation state "
                    f"for scan {scan_id}: {cleanup_exc}"
                )

            # Cancellation is an expected lifecycle event.
            # Do NOT re-raise it and produce an ASGI traceback.
            return

        # =========================================================
        # GENERAL RUNTIME ERROR HANDLING
        # =========================================================
        except Exception as exc:
            await self.db.rollback()

            if scan is None:
                scan = await self.db.get(
                    Scan,
                    scan_id,
                )

            if scan:
                scan.status = ScanStatus.FAILED
                scan.summary = (
                    "Scan failed due to a runtime exception: "
                    f"{str(exc)}"
                )

                await self.db.commit()

            await self._emit(
                AgentEvent(
                    event_type="ERROR",
                    agent_name="Orchestrator",
                    scan_id=scan_id,
                    message=(
                        f"Error during scan: {str(exc)}"
                    ),
                )
            )

            raise

        # =========================================================
        # ALWAYS CLEAN UP TASK REGISTRY
        # =========================================================
        finally:
            ScanTaskRegistry.unregister(scan_id)