"""Raw and resolved documentation page schemas with source commit metadata."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field


class DocumentPage(BaseModel):
    """Represents a single FastAPI English Markdown documentation page."""

    relative_path: str = Field(..., description="Path relative to docs/en/docs (POSIX style).")
    source_path: Path
    title: str = ""
    raw_content: str
    resolved_content: str = ""
    section_base_url: str
    includes_resolved: int = 0
    includes_missing: list[str] = Field(default_factory=list)
