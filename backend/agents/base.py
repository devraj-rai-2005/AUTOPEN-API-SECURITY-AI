# backend/agents/base.py
import json
import re
from typing import Any, Dict, List, Optional
from groq import AsyncGroq
from backend.core.config import settings
from backend.core.logging import logger


class BaseSecurityAgent:
    """Base class providing LLM execution and structured JSON repair."""

    def __init__(self, name: str, system_prompt: str):
        self.name = name
        self.system_prompt = system_prompt
        self.client = AsyncGroq(api_key=settings.GROQ_API_KEY)
        self.model = settings.GROQ_MODEL_NAME

    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: int = 2048,
    ) -> str:
        """Executes a chat completion call against Groq."""
        system_msg = {"role": "system", "content": self.system_prompt}
        full_conversation = [system_msg] + messages

        try:
            completion = await self.client.chat.completions.create(
                model=self.model,
                messages=full_conversation,  # type: ignore
                temperature=temperature if temperature is not None else settings.GROQ_TEMPERATURE,
                max_tokens=max_tokens,
                response_format={"type": "json_object"},
            )
            return completion.choices[0].message.content or ""
        except Exception as exc:
            logger.error(f"[{self.name}] Groq inference error: {exc}")
            raise

    def extract_json(self, response_text: str) -> Dict[str, Any]:
        """Extracts and parses JSON from markdown-wrapped or raw text."""
        cleaned = response_text.strip()
        # Look for ```json ... ``` or ``` ... ``` code blocks
        match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", cleaned)
        if match:
            cleaned = match.group(1).strip()

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            # Fallback: extract substring between first '{' and last '}'
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start != -1 and end != -1:
                try:
                    return json.loads(cleaned[start : end + 1])
                except json.JSONDecodeError as err:
                    logger.error(f"Failed to parse JSON substring: {err}")
            raise ValueError(f"Could not extract valid JSON from response: {response_text[:300]}")