# backend/memory/embeddings.py
from typing import List
from google import genai
from google.genai import types
from backend.core.config import settings
from backend.core.logging import logger


class GeminiEmbeddingEngine:
    """Generates 3072-dimensional embeddings via Google Gemini."""

    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model = settings.GEMINI_EMBEDDING_MODEL
        self.dimension = settings.EMBEDDING_DIMENSION

    async def get_embedding(self, text: str) -> List[float]:
        """Generates embedding for a single text string."""
        clean_text = text.replace("\n", " ").strip()
        try:
            response = self.client.models.embed_content(
                model=self.model,
                contents=clean_text,
                config=types.EmbedContentConfig(
                    output_dimensionality=self.dimension
                ),
            )
            return response.embeddings[0].values
        except Exception as exc:
            logger.error(f"Gemini embedding error: {exc}")
            raise

    async def get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Batch generation of embeddings."""
        cleaned_texts = [t.replace("\n", " ").strip() for t in texts]
        try:
            response = self.client.models.embed_content(
                model=self.model,
                contents=cleaned_texts,
                config=types.EmbedContentConfig(
                    output_dimensionality=self.dimension
                ),
            )
            return [e.values for e in response.embeddings]
        except Exception as exc:
            logger.error(f"Gemini batch embedding error: {exc}")
            raise