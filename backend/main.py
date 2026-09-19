# backend/main.py

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.router import api_router
from backend.core.config import settings
from backend.core.logging import logger
from backend.memory.vector_store import VulnerabilityVectorStore


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifecycle manager.

    PostgreSQL schema management is intentionally NOT performed here.
    Production database migrations are handled externally through:

        alembic upgrade head

    before the FastAPI server starts.
    """

    # ---------------------------------------------------------
    # Startup: Initialize Qdrant vector infrastructure
    # ---------------------------------------------------------

    logger.info("Ensuring Qdrant vector collection is configured...")

    vector_store = VulnerabilityVectorStore()

    try:
        await vector_store.init_collection()
    except Exception as exc:
        logger.warning(
            f"Qdrant connection deferred or not ready: {exc}"
        )

    logger.info(
        f"{settings.PROJECT_NAME} backend engine initialized successfully."
    )

    yield

    # ---------------------------------------------------------
    # Shutdown
    # ---------------------------------------------------------

    logger.info("Shutting down API security engine...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)


# -------------------------------------------------------------
# CORS
# -------------------------------------------------------------
#
# For local development we allow the configured frontend.
# Production ingress will be handled by Nginx.
#

allowed_origins = [
    "http://localhost:3000",
    "https://localhost",
]

if settings.ENVIRONMENT.lower() == "development":
    allowed_origins.append("http://127.0.0.1:3000")


app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------------------------------------------------
# API Router
# -------------------------------------------------------------

app.include_router(api_router)


# -------------------------------------------------------------
# Health Check
# -------------------------------------------------------------

@app.get("/health", tags=["System"])
async def health_check():
    return {
        "status": "HEALTHY",
        "model": settings.GROQ_MODEL_NAME,
        "embedding_dimensions": settings.EMBEDDING_DIMENSION,
        "environment": settings.ENVIRONMENT,
    }


# -------------------------------------------------------------
# Local Development Entry Point
# -------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
    )
