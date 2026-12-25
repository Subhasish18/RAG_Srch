"""FastAPI Depends() providers for settings, singleton embedder, Qdrant, retriever, and LLM."""

from __future__ import annotations

from functools import lru_cache

from docsbot.core.config import Settings, get_settings
from docsbot.ingestion.embedder import DenseEmbedder
from docsbot.llm.base import LLMProvider
from docsbot.llm.gemini_client import GeminiClient
from docsbot.retrieval.dense import DenseRetriever
from docsbot.retrieval.vector_store import QdrantVectorStore


def get_app_settings() -> Settings:
    """Provide cached Settings instance."""
    return get_settings()


@lru_cache(maxsize=1)
def get_dense_embedder() -> DenseEmbedder:
    """Load the FastEmbed dense model once per process."""
    return DenseEmbedder(get_settings())


@lru_cache(maxsize=1)
def get_vector_store() -> QdrantVectorStore:
    """Provide shared QdrantVectorStore client."""
    return QdrantVectorStore(get_settings())


@lru_cache(maxsize=1)
def get_dense_retriever() -> DenseRetriever:
    """Provide shared Stage 1 DenseRetriever."""
    return DenseRetriever(vector_store=get_vector_store(), embedder=get_dense_embedder())


@lru_cache(maxsize=1)
def get_llm_provider() -> LLMProvider:
    """Provide configured primary LLM provider (Stage 1: Gemini Flash-Lite)."""
    return GeminiClient(get_settings())
