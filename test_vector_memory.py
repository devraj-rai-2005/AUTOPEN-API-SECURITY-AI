# test_vector_memory.py
import asyncio
from backend.memory.vector_store import VulnerabilityVectorStore

async def main():
    store = VulnerabilityVectorStore()
    query = "GET /api/v1/orders/{order_id} retrieves sensitive invoice data"
    results = await store.search_relevant_attacks(query, limit=2)
    print(f"Retrieved {len(results)} relevant threat patterns:")
    for r in results:
        print(f"- [{r.get('owasp_category')}] {r.get('title')}")

if __name__ == "__main__":
    asyncio.run(main())