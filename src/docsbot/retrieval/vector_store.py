"""Qdrant client lifecycle, collection management, and health checks."""

from __future__ import annotations

import logging

from qdrant_client import QdrantClient, models

from docsbot.core.config import Settings
from docsbot.core.exceptions import RetrievalError

logger = logging.getLogger(__name__)

# Named vector key kept consistent so Stage 2 BM25 sparse vectors plug in seamlessly.
DENSE_VECTOR_NAME = "dense"
SPARSE_VECTOR_NAME = "bm25"


class QdrantVectorStore:
    """Manages connection and collection lifecycle for Qdrant."""

    def __init__(self, settings: Settings, client: QdrantClient | None = None) -> None:
        self._settings = settings
        self.default_collection = settings.qdrant_collection_name
        self._client = client or QdrantClient(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key or None,
            timeout=30,
        )

    @property
    def client(self) -> QdrantClient:
        """Underlying QdrantClient instance."""
        return self._client

    def collection_exists(self, collection_name: str | None = None) -> bool:
        """Check whether the given collection exists."""
        target = collection_name or self.default_collection
        try:
            return bool(self._client.collection_exists(collection_name=target))
        except Exception as exc:
            raise RetrievalError(
                f"Cannot reach Qdrant at {self._settings.qdrant_url}: {exc}. "
                "Ensure Qdrant is running (`docker compose up -d qdrant`)."
            ) from exc

    def ensure_collection(
        self, collection_name: str | None = None, dense_dimension: int = 384
    ) -> None:
        """Create collection with named dense vector config if it does not already exist."""
        target = collection_name or self.default_collection
        if self.collection_exists(target):
            info = self._client.get_collection(collection_name=target)
            vectors_cfg = info.config.params.vectors
            if isinstance(vectors_cfg, dict) and DENSE_VECTOR_NAME in vectors_cfg:
                existing_dim = vectors_cfg[DENSE_VECTOR_NAME].size
                if existing_dim != dense_dimension:
                    raise RetrievalError(
                        f"Vector dimension mismatch in '{target}': collection has {existing_dim}, "
                        f"model '{self._settings.dense_embedding_model}' produces {dense_dimension}. "
                        "Run `python scripts/reset_qdrant_collection.py` and re-index."
                    )
            return

        logger.info("Creating Qdrant collection '%s' (dense_dim=%d)...", target, dense_dimension)
        self._client.create_collection(
            collection_name=target,
            vectors_config={
                DENSE_VECTOR_NAME: models.VectorParams(
                    size=dense_dimension,
                    distance=models.Distance.COSINE,
                )
            },
        )

    def recreate_collection(
        self, collection_name: str | None = None, dense_dimension: int = 384
    ) -> None:
        """Delete the collection if present and create a fresh one."""
        target = collection_name or self.default_collection
        if self.collection_exists(target):
            logger.warning("Deleting existing Qdrant collection '%s'...", target)
            self._client.delete_collection(collection_name=target)
        self.ensure_collection(collection_name=target, dense_dimension=dense_dimension)

    def health_check(self) -> tuple[bool, int | None]:
        """Return (is_healthy, point_count) for readiness checks."""
        try:
            if not self._client.collection_exists(self.default_collection):
                return True, 0
            info = self._client.get_collection(self.default_collection)
            return True, info.points_count
        except Exception:
            return False, None
