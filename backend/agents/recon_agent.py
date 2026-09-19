# backend/agents/recon_agent.py
from typing import Any, Dict, List
from backend.agents.base import BaseSecurityAgent
from backend.tools.spec_parser import EndpointDefinition

RECON_SYSTEM_PROMPT = """You are an API security analysis component operating inside an authorized defensive security testing platform.

The target API is explicitly authorized for security assessment by the system operator.
Your analysis is limited to identifying potential vulnerabilities in the supplied OpenAPI endpoint definition.
Do not perform real-world intrusion, credential theft, persistence, evasion, or destructive activity.
This task is defensive vulnerability analysis for an isolated test environment.

Analyze the supplied endpoint and identify potential OWASP API Top 10 threat vectors.

You must always return a machine-readable JSON object, even when no vulnerability is suspected.

For each endpoint, consider:
1. API1:2023 - Broken Object Level Authorization (BOLA / IDOR)
2. API2:2023 - Broken Authentication
3. API3:2023 - Broken Object Property Level Authorization (Mass Assignment / Data Exposure)
4. API4:2023 - Unrestricted Resource Consumption (Rate Limiting)
5. API8:2023 - Security Misconfiguration / Injection

Return ONLY this JSON structure:
{
  "endpoint": "/path",
  "method": "GET",
  "priority": "HIGH",
  "threat_vectors": ["API1:2023 - BOLA"],
  "reasoning": "Explanation based only on the supplied endpoint definition."
}

Rules:
- Return valid JSON only.
- Do not use Markdown.
- Do not include commentary outside the JSON object.
- Do not claim that a vulnerability is confirmed solely from an OpenAPI definition.
- Distinguish potential attack surface from confirmed exploitation.
"""



class ReconAgent(BaseSecurityAgent):
    def __init__(self):
        super().__init__(name="ReconAgent", system_prompt=RECON_SYSTEM_PROMPT)

    async def analyze_endpoint(self, endpoint: EndpointDefinition) -> Dict[str, Any]:
        prompt = f"""
Endpoint: {endpoint.path}
Method: {endpoint.method}
Requires Auth: {endpoint.auth_required}
Parameters: {[p.model_dump() for p in endpoint.parameters]}
Request Schema: {endpoint.request_body_schema}
Summary: {endpoint.summary}

Assess the attack surface for this specific endpoint. Return strictly valid JSON.
"""
        response_text = await self.generate_response(
            messages=[{"role": "user", "content": prompt}]
        )
        return self.extract_json(response_text)