import uuid
from typing import Any, Dict, List, Optional
from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models as qmodels
from backend.core.config import settings
from backend.core.logging import logger
from backend.memory.embeddings import GeminiEmbeddingEngine


class VulnerabilityVectorStore:
    """Manages semantic vulnerability patterns using Qdrant and 3072d vectors."""

    def __init__(self):
        self.client = AsyncQdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT,
        )
        self.collection_name = settings.QDRANT_COLLECTION_NAME
        self.embedder = GeminiEmbeddingEngine()

    async def init_collection(self):
        """Creates the Qdrant collection if it does not already exist."""
        collections = await self.client.get_collections()
        existing = [c.name for c in collections.collections]

        if self.collection_name not in existing:
            await self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=qmodels.VectorParams(
                    size=settings.EMBEDDING_DIMENSION,
                    distance=qmodels.Distance.COSINE,
                ),
            )
            logger.info(
                f"Created Qdrant collection '{self.collection_name}' with {settings.EMBEDDING_DIMENSION} dimensions."
            )

    async def upsert_pattern(
        self,
        owasp_category: str,
        title: str,
        description: str,
        attack_technique: str,
        sample_payload: Dict[str, Any],
        pattern_id: Optional[str] = None,
    ):
        """Indexes an attack vector pattern into Qdrant."""
        pid = pattern_id or str(uuid.uuid4())
        content_to_embed = f"{owasp_category} {title}: {description} Technique: {attack_technique}"
        vector = await self.embedder.get_embedding(content_to_embed)

        payload = {
            "owasp_category": owasp_category,
            "title": title,
            "description": description,
            "attack_technique": attack_technique,
            "sample_payload": sample_payload,
        }

        await self.client.upsert(
            collection_name=self.collection_name,
            points=[
                qmodels.PointStruct(
                    id=pid,
                    vector=vector,
                    payload=payload,
                )
            ],
        )

    async def search_relevant_attacks(
        self, endpoint_context: str, limit: int = 3
    ) -> List[Dict[str, Any]]:
        """Queries Qdrant for exploit techniques most relevant to an endpoint signature."""
        
        query_vector = await self.embedder.get_embedding(endpoint_context)

        results = await self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=limit,
            with_payload=True,
        )

        return [
            hit.payload
            for hit in results.points
            if hit.payload
        ]