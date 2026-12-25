"""Idempotent batched upsert of dense vectors and chunk payloads into Qdrant."""

from __future__ import annotations

import logging
from collections.abc import Sequence

from qdrant_client import models

from docsbot.ingestion.embedder import DenseEmbedder
from docsbot.retrieval.vector_store import DENSE_VECTOR_NAME, QdrantVectorStore
from docsbot.schemas.chunk import DocChunk

logger = logging.getLogger(__name__)


class QdrantIndexer:
    """Embeds and upserts DocChunk batches into Qdrant using deterministic point IDs."""

    def __init__(self, vector_store: QdrantVectorStore, embedder: DenseEmbedder) -> None:
        self._store = vector_store
        self._embedder = embedder

    def index_chunks(
        self,
        chunks: Sequence[DocChunk],
        collection_name: str | None = None,
        batch_size: int = 64,
    ) -> int:
        """Ensure collection exists and upsert all chunks in batches."""
        if not chunks:
            return 0

        target = collection_name or self._store.default_collection
        self._store.ensure_collection(
            collection_name=target, dense_dimension=self._embedder.dimension
        )

        total = len(chunks)
        for start in range(0, total, batch_size):
            batch = chunks[start : start + batch_size]
            vectors = self._embedder.embed_documents([c.text for c in batch], batch_size=batch_size)
            points = [
                models.PointStruct(
                    id=chunk.id,
                    vector={DENSE_VECTOR_NAME: vec},
                    payload=chunk.model_dump(),
                )
                for chunk, vec in zip(batch, vectors, strict=True)
            ]
            self._store.client.upsert(collection_name=target, points=points, wait=True)
            logger.info(
                "Upserted chunks %d-%d / %d into '%s'",
                start + 1,
                min(start + batch_size, total),
                total,
                target,
            )

        return total
