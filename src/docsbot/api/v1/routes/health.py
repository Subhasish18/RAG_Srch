"""Liveness and readiness endpoints (Qdrant connectivity, collection count, model config)."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from docsbot.api.dependencies import get_app_settings, get_vector_store
from docsbot.api.v1.schemas.health import HealthResponse
from docsbot.core.config import Settings
from docsbot.retrieval.vector_store import QdrantVectorStore

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check(
    settings: Settings = Depends(get_app_settings),  # noqa: B008
    store: QdrantVectorStore = Depends(get_vector_store),  # noqa: B008
) -> HealthResponse:
    """Report API liveness and Qdrant readiness."""
    qdrant_ok, points_count = store.health_check()
    llm_model = (
        settings.gemini_model if settings.primary_llm_provider == "gemini" else settings.groq_model
    )
    return HealthResponse(
        status="ok" if qdrant_ok else "degraded",
        app_name=settings.app_name,
        qdrant_healthy=qdrant_ok,
        indexed_points=points_count,
        collection_name=settings.qdrant_collection_name,
        dense_model=settings.dense_embedding_model,
        llm_provider=str(settings.primary_llm_provider),
        llm_model=llm_model,
    )
