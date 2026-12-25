"""Safely delete and recreate the Qdrant collection (use after embedding model changes)."""

from __future__ import annotations

import argparse

from docsbot.core.config import get_settings
from docsbot.core.logging import configure_logging
from docsbot.ingestion.embedder import DenseEmbedder
from docsbot.retrieval.vector_store import QdrantVectorStore


def main() -> None:
    """Delete and recreate the configured Qdrant collection."""
    settings = get_settings()
    configure_logging(settings.log_level)

    parser = argparse.ArgumentParser(description="Reset the configured Qdrant collection.")
    parser.add_argument("--collection", default=settings.qdrant_collection_name)
    parser.add_argument("--yes", action="store_true", help="Skip interactive confirmation.")
    args = parser.parse_args()

    if not args.yes:
        reply = (
            input(f"Delete and recreate Qdrant collection '{args.collection}'? [y/N]: ")
            .strip()
            .lower()
        )
        if reply not in {"y", "yes"}:
            print("Aborted.")
            return

    store = QdrantVectorStore(settings)
    embedder = DenseEmbedder(settings)
    dim = embedder.dimension
    store.recreate_collection(collection_name=args.collection, dense_dimension=dim)
    print(f"Recreated collection '{args.collection}' (dense_dim={dim}).")


if __name__ == "__main__":
    main()
