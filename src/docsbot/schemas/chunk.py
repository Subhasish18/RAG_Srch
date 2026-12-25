"""Chunk schema (stable ID, file path, heading hierarchy, section anchor URL, text)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class DocChunk(BaseModel):
    """A single heading-aware documentation chunk stored in Qdrant."""

    id: str = Field(
        ..., description="Deterministic UUID derived from file path, index, and content."
    )
    chunk_key: str = Field(
        ...,
        description="Human-readable identifier used in citations (e.g., tutorial/first-steps#0).",
    )
    file_path: str = Field(..., description="POSIX relative path under docs/en/docs.")
    heading: str = Field(..., description="Immediate section heading for this chunk.")
    heading_path: list[str] = Field(default_factory=list, description="Full heading breadcrumb.")
    section_anchor: str = Field(default="", description="URL slug anchor for the heading.")
    section_url: str = Field(..., description="Canonical FastAPI documentation section URL.")
    chunk_index: int = Field(..., ge=0)
    token_count: int = Field(..., ge=0)
    text: str = Field(..., min_length=1)
    has_code_block: bool = False
    commit_sha: str = ""
