"""Shared type aliases, enums, and lightweight protocol definitions."""

from __future__ import annotations

from enum import StrEnum


class RetrievalMode(StrEnum):
    """Supported retrieval modes for serving and Stage 2 evaluation."""

    DENSE_ONLY = "dense_only"
    BM25_ONLY = "bm25_only"
    HYBRID_RRF = "hybrid_rrf"
    HYBRID_RRF_RERANK = "hybrid_rrf_rerank"
    NO_SEARCH = "no_search"


class LLMProviderName(StrEnum):
    """Supported LLM providers configured behind the llm/ gateway."""

    GEMINI = "gemini"
    GROQ = "groq"


class AppEnv(StrEnum):
    """Application runtime environment."""

    DEVELOPMENT = "development"
    TEST = "test"
    PRODUCTION = "production"
