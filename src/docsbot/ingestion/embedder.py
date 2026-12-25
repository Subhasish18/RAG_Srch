"""Local dense embedding wrapper via FastEmbed (loaded once and reused)."""

from __future__ import annotations

import logging
from collections.abc import Sequence

from fastembed import TextEmbedding

from docsbot.core.config import Settings

logger = logging.getLogger(__name__)


class DenseEmbedder:
    """Wrapper around FastEmbed `TextEmbedding` for local dense vectors."""

    def __init__(self, settings: Settings) -> None:
        self._model_name = settings.dense_embedding_model
        settings.fastembed_cache_path.mkdir(parents=True, exist_ok=True)
        logger.info("Loading FastEmbed dense model '%s'...", self._model_name)
        self._model = TextEmbedding(
            model_name=self._model_name,
            cache_dir=str(settings.fastembed_cache_path),
        )
        self._dimension: int | None = None

    @property
    def model_name(self) -> str:
        """Configured dense embedding model name."""
        return self._model_name

    @property
    def dimension(self) -> int:
        """Vector dimensionality discovered from the loaded model."""
        if self._dimension is None:
            sample = next(iter(self._model.embed(["dimension probe"])))
            self._dimension = len(sample)
        return self._dimension

    def embed_documents(self, texts: Sequence[str], batch_size: int = 64) -> list[list[float]]:
        """Embed documentation chunks into dense float vectors."""
        if not texts:
            return []
        return [vec.tolist() for vec in self._model.embed(list(texts), batch_size=batch_size)]

    def embed_query(self, query: str) -> list[float]:
        """Embed a single developer query."""
        return self.embed_documents([query], batch_size=1)[0]
