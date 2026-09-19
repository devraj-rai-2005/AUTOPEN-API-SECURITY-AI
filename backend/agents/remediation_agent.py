# backend/agents/remediation_agent.py
from typing import Any, Dict
from backend.agents.base import BaseSecurityAgent
from backend.core.cvss_engine import DeterministicCVSSEngine
from backend.core.redaction import RedactionEngine
from backend.tools.http_runner import ExecutionResult

REMEDIATION_SYSTEM_PROMPT = """You are a Senior Application Security Remediation Engineer.
Given a verified vulnerability and execution trace, provide an actionable remediation report.

Return strictly a JSON object:
{
  "title": "Clear vulnerability title",
  "description": "Thorough explanation of root cause and impact",
  "cvss_vector": "CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:N",
  "reproduction_curl": "curl -X ...",
  "remediation_advice": "Step-by-step guidance on fixing the endpoint",
  "remediation_code": "Code snippet showing how to implement the fix"
}
"""

class RemediationAgent(BaseSecurityAgent):
    def __init__(self):
        super().__init__(name="RemediationAgent", system_prompt=REMEDIATION_SYSTEM_PROMPT)

    async def generate_remediation(
        self,
        endpoint: str,
        method: str,
        owasp_category: str,
        verdict: Dict[str, Any],
        trace: ExecutionResult,
    ) -> Dict[str, Any]:
        # Redact secrets before sending to LLM context
        safe_headers = RedactionEngine.redact_headers(trace.request_headers)
        safe_body = RedactionEngine.redact_json_payload(trace.request_payload)

        prompt = f"""
Endpoint: {method} {endpoint}
Vulnerability Category: {owasp_category}
Critic Verdict: {verdict.get('verdict_reasoning')}

Exploit Details:
- Request Headers: {safe_headers}
- Request Body: {safe_body}
- Status Code: {trace.response_status}
- Response Body Snippet: {trace.response_body[:1000]}

Generate the CVSS v3.1 vector string, reproduction curl, and remediation patch. Return strictly valid JSON.
"""
        response_text = await self.generate_response(
            messages=[{"role": "user", "content": prompt}]
        )
        report = self.extract_json(response_text)

        # Calculate CVSS deterministically — never trust an LLM's raw score
        candidate_vector = report.get("cvss_vector", "")
        base_score, verified_vector, calculated_severity = DeterministicCVSSEngine.calculate_score(candidate_vector)

        report["cvss_score"] = base_score
        report["cvss_vector"] = verified_vector
        report["severity"] = calculated_severity
        report["reproduction_curl"] = RedactionEngine.redact_string(report.get("reproduction_curl", ""))

        return report