# backend/core/config.py

import json
from typing import List, Union

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ============================================================
    # Server Information
    # ============================================================

    PROJECT_NAME: str = "Autonomous API Pen-Testing Engine"
    ENVIRONMENT: str = "development"
    PORT: int = 8000
    HOST: str = "0.0.0.0"

    # ============================================================
    # LLM Settings - Groq
    # ============================================================

    GROQ_API_KEY: str = Field(
        ...,
        description="Groq API key for LLM inference",
    )

    GROQ_MODEL_NAME: str = "openai/gpt-oss-120b"

    # Low temperature for deterministic:
    # - payload generation
    # - vulnerability verification
    # - security reasoning
    GROQ_TEMPERATURE: float = 0.1

    # ============================================================
    # Embeddings Settings - Google Gemini
    # ============================================================

    GEMINI_API_KEY: str = Field(
        ...,
        description="Google Gemini API key for embeddings",
    )

    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"

    EMBEDDING_DIMENSION: int = 3072

    # ============================================================
    # Production Database - PostgreSQL
    # ============================================================

    POSTGRES_USER: str = "postgres"

    POSTGRES_PASSWORD: str = Field(
        ...,
        description="PostgreSQL database password",
    )

    # Docker Compose service name.
    # For local development, override with:
    # POSTGRES_SERVER=localhost
    POSTGRES_SERVER: str = "postgres"

    POSTGRES_PORT: int = 5432

    POSTGRES_DB: str = "api_pen_test"

    @property
    def ASYNC_DATABASE_URL(self) -> str:
        """
        PostgreSQL async connection URL used by SQLAlchemy.

        Uses asyncpg as the PostgreSQL async driver.
        """

        return (
            f"postgresql+asyncpg://"
            f"{self.POSTGRES_USER}:"
            f"{self.POSTGRES_PASSWORD}@"
            f"{self.POSTGRES_SERVER}:"
            f"{self.POSTGRES_PORT}/"
            f"{self.POSTGRES_DB}"
        )

    # ============================================================
    # Vector Storage - Qdrant
    # ============================================================

    QDRANT_HOST: str = "localhost"

    QDRANT_PORT: int = 6333

    QDRANT_COLLECTION_NAME: str = "api_vuln_knowledge"

    # ============================================================
    # Security Guardrails & Rate Controls
    # ============================================================

    ALLOWED_TARGET_DOMAINS: Union[
        List[str],
        str,
    ] = [
        "localhost",
        "127.0.0.1",
        "staging.local",
    ]

    MAX_REQUESTS_PER_SECOND: float = 5.0

    REQUEST_TIMEOUT_SECONDS: float = 10.0

    # ============================================================
    # Authentication & Security
    # ============================================================

    SYSTEM_API_KEY: str = Field(
        ...,
        description="System API key used for protected API access",
    )

    JWT_SECRET_KEY: str = Field(
        ...,
        description="Secret key used to sign JWT access tokens",
    )

    # ============================================================
    # Environment Variable Validators
    # ============================================================

    @field_validator(
        "ALLOWED_TARGET_DOMAINS",
        mode="before",
    )
    @classmethod
    def assemble_allowed_domains(
        cls,
        v: Union[str, List[str]],
    ) -> List[str]:
        """
        Supports both JSON list and comma-separated environment
        variable formats.

        Examples:

        ALLOWED_TARGET_DOMAINS=["localhost","127.0.0.1"]

        or

        ALLOWED_TARGET_DOMAINS=localhost,127.0.0.1
        """

        if isinstance(v, str):
            try:
                parsed = json.loads(v)

                if isinstance(parsed, list):
                    return [
                        d.strip().lower()
                        for d in parsed
                    ]

            except Exception:
                return [
                    d.strip().lower()
                    for d in v.split(",")
                    if d.strip()
                ]

        return [
            d.strip().lower()
            for d in v
        ]


# ================================================================
# Global Settings Instance
# ================================================================

settings = Settings()