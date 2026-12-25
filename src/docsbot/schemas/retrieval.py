"""Retrieval query, scored chunk candidate, and retrieval trace schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field

from docsbot.core.types import RetrievalMode
from docsbot.schemas.chunk import DocChunk


class RetrievedChunk(BaseModel):
    """A chunk returned by Qdrant retrieval with its relevance score and rank."""

    chunk: DocChunk
    score: float
    rank: int = Field(..., ge=1)
    source: str = Field(default="dense", description="dense | bm25 | rrf | rerank")


class RetrievalResult(BaseModel):
    """Structured output of a retrieval call."""

    query: str
    mode: RetrievalMode
    candidates: list[RetrievedChunk] = Field(default_factory=list)
    latency_ms: float = 0.0
