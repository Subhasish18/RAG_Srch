"""Discover and load FastAPI English Markdown docs plus license/commit metadata."""

from __future__ import annotations

import logging
from pathlib import Path

from docsbot.core.constants import FASTAPI_DOCS_BASE_URL
from docsbot.core.exceptions import IngestionError
from docsbot.schemas.common import SourceManifest
from docsbot.schemas.document import DocumentPage

logger = logging.getLogger(__name__)


def build_doc_base_url(relative_posix_path: str, base_url: str = FASTAPI_DOCS_BASE_URL) -> str:
    """Convert a docs/en/docs relative Markdown path into its canonical FastAPI URL."""
    base = base_url.rstrip("/")
    normalized = relative_posix_path.strip("/")
    if normalized == "index.md":
        return f"{base}/"
    if normalized.endswith("/index.md"):
        slug = normalized[: -len("/index.md")]
        return f"{base}/{slug}/"
    if normalized.endswith(".md"):
        slug = normalized[: -len(".md")]
        return f"{base}/{slug}/"
    return f"{base}/{normalized}/"


def load_source_manifest(manifest_path: Path) -> SourceManifest | None:
    """Load the saved FastAPI source manifest JSON if it exists."""
    if not manifest_path.exists():
        logger.warning("Source manifest not found at %s", manifest_path)
        return None
    return SourceManifest.model_validate_json(manifest_path.read_text(encoding="utf-8"))


def load_markdown_pages(raw_dir: Path, max_pages: int | None = None) -> list[DocumentPage]:
    """Load all FastAPI English Markdown files under `raw_dir/docs/en/docs`."""
    docs_root = raw_dir / "docs" / "en" / "docs"
    if not docs_root.exists():
        raise IngestionError(
            f"FastAPI docs directory not found at {docs_root}. "
            "Run `python scripts/fetch_fastapi_docs.py` first."
        )

    md_files = sorted(p for p in docs_root.rglob("*.md") if p.is_file())
    if max_pages is not None:
        md_files = md_files[:max_pages]

    pages: list[DocumentPage] = []
    for path in md_files:
        rel_posix = path.relative_to(docs_root).as_posix()
        content = path.read_text(encoding="utf-8", errors="replace")
        pages.append(
            DocumentPage(
                relative_path=rel_posix,
                source_path=path,
                raw_content=content,
                section_base_url=build_doc_base_url(rel_posix),
            )
        )

    logger.info("Loaded %d Markdown pages from %s", len(pages), docs_root)
    return pages
