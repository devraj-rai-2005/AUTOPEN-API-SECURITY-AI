# backend/memory/seed_data.py
import asyncio
from backend.memory.vector_store import VulnerabilityVectorStore
from backend.core.logging import logger

SECURITY_KNOWLEDGE_BASE = [
    {
        "owasp_category": "API1:2023 - Broken Object Level Authorization (BOLA)",
        "title": "Identifier Substitution in Path Parameters",
        "description": "Endpoints accepting entity IDs in URL paths often fail to verify if the requesting subject owns the requested object.",
        "attack_technique": "Substitute path parameters with sequential IDs (e.g. 1 -> 2), negative numbers, or UUIDs of distinct test tenants.",
        "sample_payload": {"path_parameter_swap": {"original": "1001", "exploit_candidate": "1002"}},
    },
    {
        "owasp_category": "API2:2023 - Broken Authentication",
        "title": "Missing or Stripped Bearer Token Verification",
        "description": "Critical routes process state-changing transactions without verifying JWT presence, signature, or expiry.",
        "attack_technique": "Send HTTP request omitting the Authorization header, using 'Bearer null', or supplying an invalid signature.",
        "sample_payload": {"headers": {"Authorization": ""}},
    },
    {
        "owasp_category": "API3:2023 - Broken Object Property Level Authorization",
        "title": "Mass Assignment via Privileged Fields",
        "description": "Endpoints accepting JSON request bodies bind all user inputs directly to internal data models without property filtering.",
        "attack_technique": "Inject privileged administrative parameters like is_admin, role, permissions, or verified into user updates.",
        "sample_payload": {"json_body": {"role": "admin", "is_admin": True, "tier": "enterprise"}},
    },
    {
        "owasp_category": "API4:2023 - Unrestricted Resource Consumption",
        "title": "Missing Pagination Caps and Rate Throttles",
        "description": "Endpoints returning list resources allow users to request excessive records or fire requests unthrottled.",
        "attack_technique": "Inject large pagination query params like limit=1000000 or size=999999 to cause memory pressure.",
        "sample_payload": {"query_params": {"limit": 50000, "page_size": 99999}},
    },
    {
        "owasp_category": "API8:2023 - Security Misconfiguration / SQL Injection",
        "title": "Tautological SQL Injections in Query Filters",
        "description": "Database query builder concatenates user inputs directly into WHERE clauses without parameterized statements.",
        "attack_technique": "Inject classic boolean SQL injection strings like ' OR 1=1-- or ' UNION SELECT NULL-- into search/filter fields.",
        "sample_payload": {"query_params": {"search": "test' OR '1'='1"}},
    },
]


async def seed_knowledge_base():
    """Initializes Qdrant collection and seeds OWASP security vectors."""
    store = VulnerabilityVectorStore()
    await store.init_collection()

    for entry in SECURITY_KNOWLEDGE_BASE:
        await store.upsert_pattern(
            owasp_category=entry["owasp_category"],
            title=entry["title"],
            description=entry["description"],
            attack_technique=entry["attack_technique"],
            sample_payload=entry["sample_payload"],
        )
    logger.info("Successfully seeded OWASP API vulnerability knowledge base.")


if __name__ == "__main__":
    asyncio.run(seed_knowledge_base())