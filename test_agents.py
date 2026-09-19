# test_agents.py
import asyncio
from backend.agents.recon_agent import ReconAgent
from backend.agents.critic_agent import CriticAgent
from backend.tools.spec_parser import EndpointDefinition
from backend.tools.http_runner import ExecutionResult

async def main():
    print("Testing ReconAgent with Groq (openai/gpt-oss-120b)...")
    recon = ReconAgent()
    ep = EndpointDefinition(
        path="/api/v1/users/{id}",
        method="GET",
        summary="Fetch user details by ID",
        auth_required=True
    )
    recon_result = await recon.analyze_endpoint(ep)
    print(f"Recon Verdict: {recon_result.get('priority')} | Threats: {recon_result.get('threat_vectors')}")

    print("\nTesting CriticAgent false-positive filter...")
    critic = CriticAgent()
    mock_trace = ExecutionResult(
        endpoint="/api/v1/users/999",
        method="GET",
        request_headers={"Authorization": "Bearer invalid_token"},
        request_payload=None,
        response_status=401,
        response_headers={"content-type": "application/json"},
        response_body='{"error": "Unauthorized access"}',
        latency_ms=45.2
    )
    verdict = await critic.evaluate_response(
        hypothesis="Accessing another user profile with invalid token should fail",
        threat_vector="API2:2023 - Broken Authentication",
        execution_result=mock_trace
    )
    print(f"Critic Assessment: is_vulnerable={verdict.get('is_vulnerable')} | Reason: {verdict.get('verdict_reasoning')}")

if __name__ == "__main__":
    asyncio.run(main())