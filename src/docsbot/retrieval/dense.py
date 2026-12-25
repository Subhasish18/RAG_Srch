"""Dense semantic vector search baseline (`BAAI/bge-small-en-v1.5`)."""

from __future__ import annotations

import time

from docsbot.core.exceptions import RetrievalError
from docsbot.core.types import RetrievalMode
from docsbot.ingestion.embedder import DenseEmbedder
from docsbot.retrieval.vector_store import DENSE_VECTOR_NAME, QdrantVectorStore
from docsbot.schemas.chunk import DocChunk
from docsbot.schemas.retrieval import RetrievalResult, RetrievedChunk


class DenseRetriever:
    """Stage 1 dense-only retriever returning the top-k matching documentation chunks."""

    def __init__(self, vector_store: QdrantVectorStore, embedder: DenseEmbedder) -> None:
        self._store = vector_store
        self._embedder = embedder

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        collection_name: str | None = None,
    ) -> RetrievalResult:
        """Embed `query` and fetch the top `top_k` chunks from Qdrant."""
        if not query.strip():
            return RetrievalResult(query=query, mode=RetrievalMode.DENSE_ONLY)

        target = collection_name or self._store.default_collection
        started = time.perf_counter()
        query_vector = self._embedder.embed_query(query)

        try:
            response = self._store.client.query_points(
                collection_name=target,
                query=query_vector,
                using=DENSE_VECTOR_NAME,
                limit=top_k,
                with_payload=True,
            )
        except Exception as exc:
            raise RetrievalError(f"Qdrant dense query failed on '{target}': {exc}") from exc

        candidates: list[RetrievedChunk] = []
        for rank, point in enumerate(response.points, start=1):
            payload = point.payload or {}
            chunk = DocChunk.model_validate(payload)
            candidates.append(
                RetrievedChunk(
                    chunk=chunk,
                    score=float(point.score),
                    rank=rank,
                    source="dense",
                )
            )

        elapsed_ms = (time.perf_counter() - started) * 1000.0
        return RetrievalResult(
            query=query,
            mode=RetrievalMode.DENSE_ONLY,
            candidates=candidates,
            latency_ms=round(elapsed_ms, 2),
        )
