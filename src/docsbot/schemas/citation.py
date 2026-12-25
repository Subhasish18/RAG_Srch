"""Citation claim, source chunk reference, and verification verdict schemas."""

from __future__ import annotations

from pydantic import BaseModel


class Citation(BaseModel):
    """A citation linking part of an answer to a retrieved documentation chunk."""

    chunk_key: str
    heading: str
    file_path: str
    section_url: str
    score: float | None = None
    verified: bool = True
