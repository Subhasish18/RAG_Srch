"""Deterministic chunk ID generator to prevent duplicate vectors on re-ingestion."""

from __future__ import annotations

import hashlib
import uuid

_DOCSBOT_NAMESPACE = uuid.UUID("a3f8b420-6f4e-4b3a-9c71-2a5f6d1e8b90")


def make_chunk_key(file_path: str, chunk_index: int) -> str:
    """Create a readable citation identifier (e.g., `tutorial/first-steps#0`)."""
    stem = file_path.removesuffix(".md")
    return f"{stem}#{chunk_index}"


def make_chunk_id(file_path: str, chunk_index: int, content: str) -> str:
    """Create a deterministic UUIDv5 suitable as a Qdrant point ID."""
    content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]
    seed = f"{file_path}|{chunk_index}|{content_hash}"
    return str(uuid.uuid5(_DOCSBOT_NAMESPACE, seed))
