"""Common envelopes, status enums, and metadata models."""

from __future__ import annotations

from datetime import UTC, datetime

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    """Return a timezone-aware UTC timestamp."""
    return datetime.now(UTC)


class SourceManifest(BaseModel):
    """Metadata recording the exact FastAPI documentation snapshot indexed."""

    repo_url: str
    ref: str
    commit_sha: str
    license_name: str
    fetched_at: datetime = Field(default_factory=utc_now)
    markdown_file_count: int = 0
    docs_src_file_count: int = 0
