"""End-to-end Stage 1 ingestion orchestrator and CLI entrypoint (`docsbot-ingest`)."""

from __future__ import annotations

import argparse
import logging

from docsbot.core.config import Settings, get_settings
from docsbot.core.logging import configure_logging
from docsbot.ingestion.chunker import chunk_document_page
from docsbot.ingestion.embedder import DenseEmbedder
from docsbot.ingestion.include_resolver import resolve_page_includes
from docsbot.ingestion.indexer import QdrantIndexer
from docsbot.ingestion.loader import load_markdown_pages, load_source_manifest
from docsbot.retrieval.vector_store import QdrantVectorStore
from docsbot.schemas.chunk import DocChunk

logger = logging.getLogger(__name__)


def build_chunks(
    settings: Settings,
    max_pages: int | None = None,
) -> tuple[list[DocChunk], int, int]:
    """Load, resolve includes, and chunk FastAPI Markdown docs without touching Qdrant."""
    manifest = load_source_manifest(settings.docs_manifest_path)
    commit_sha = manifest.commit_sha if manifest else ""

    pages = load_markdown_pages(settings.docs_raw_dir, max_pages=max_pages)
    all_chunks: list[DocChunk] = []
    total_includes = 0
    total_missing = 0

    for page in pages:
        resolved = resolve_page_includes(page, repo_root=settings.docs_raw_dir)
        total_includes += resolved.includes_resolved
        total_missing += len(resolved.includes_missing)
        page_chunks = chunk_document_page(
            resolved,
            commit_sha=commit_sha,
            min_tokens=settings.chunk_min_tokens,
            max_tokens=settings.chunk_max_tokens,
            overlap_tokens=settings.chunk_overlap_tokens,
        )
        all_chunks.extend(page_chunks)

    logger.info(
        "Built %d chunks from %d pages (includes resolved=%d, missing=%d)",
        len(all_chunks),
        len(pages),
        total_includes,
        total_missing,
    )
    return all_chunks, total_includes, total_missing


def run_ingestion(
    settings: Settings,
    recreate: bool = False,
    max_pages: int | None = None,
    batch_size: int = 64,
) -> int:
    """Execute the full ingestion pipeline: load -> resolve -> chunk -> embed -> index."""
    chunks, includes_ok, includes_missing = build_chunks(settings, max_pages=max_pages)
    embedder = DenseEmbedder(settings)
    store = QdrantVectorStore(settings)

    if recreate:
        store.recreate_collection(
            collection_name=settings.qdrant_collection_name,
            dense_dimension=embedder.dimension,
        )

    indexer = QdrantIndexer(store, embedder)
    indexed = indexer.index_chunks(
        chunks,
        collection_name=settings.qdrant_collection_name,
        batch_size=batch_size,
    )
    logger.info(
        "Ingestion complete: indexed=%d chunks | includes_resolved=%d | includes_missing=%d",
        indexed,
        includes_ok,
        includes_missing,
    )
    return indexed


def cli_main() -> None:
    """CLI entrypoint for `docsbot-ingest` and `scripts/run_ingest.py`."""
    settings = get_settings()
    configure_logging(settings.log_level)

    parser = argparse.ArgumentParser(description="Ingest FastAPI Markdown docs into Qdrant.")
    parser.add_argument(
        "--recreate", action="store_true", help="Delete and recreate collection before indexing."
    )
    parser.add_argument(
        "--max-pages", type=int, default=None, help="Limit pages (handy for quick smoke tests)."
    )
    parser.add_argument("--batch-size", type=int, default=64)
    args = parser.parse_args()

    count = run_ingestion(
        settings=settings,
        recreate=args.recreate,
        max_pages=args.max_pages,
        batch_size=args.batch_size,
    )
    print(f"OK | indexed_chunks={count} | collection={settings.qdrant_collection_name}")


if __name__ == "__main__":
    cli_main()
