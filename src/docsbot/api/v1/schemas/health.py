"""Health and readiness response models."""

from __future__ import annotations

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Liveness and dependency readiness payload."""

    status: str
    app_name: str
    qdrant_healthy: bool
    indexed_points: int | None = None
    collection_name: str
    dense_model: str
    llm_provider: str
    llm_model: str
