"""Request/response models for Stage 1 `/ask`."""

from __future__ import annotations

from pydantic import BaseModel, Field

from docsbot.schemas.citation import Citation


class AskRequest(BaseModel):
    """Developer question submitted to `/ask`."""

    question: str = Field(..., min_length=2, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=20)
    include_chunks: bool = Field(
        default=False,
        description="When true, include raw retrieved chunk excerpts for inspection.",
    )


class RetrievedChunkDebug(BaseModel):
    """Lightweight debug view of a retrieved chunk."""

    chunk_key: str
    heading: str
    section_url: str
    score: float
    token_count: int
    has_code_block: bool
    text: str


class AskResponse(BaseModel):
    """Grounded answer with verified source links and basic telemetry."""

    question: str
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    provider: str
    model: str
    cached: bool = False
    retrieval_latency_ms: float = 0.0
    llm_latency_ms: float = 0.0
    total_latency_ms: float = 0.0
    retrieved_chunks: list[RetrievedChunkDebug] | None = None
