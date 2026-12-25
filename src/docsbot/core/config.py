"""Pydantic Settings loader reading all runtime config from environment / .env.

Model names, Qdrant host/collection, chunk sizes, and rate-limit settings live here
so model renames or free-tier adjustments never require code edits.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from docsbot.core.constants import (
    DEFAULT_AGENT_MAX_STEPS,
    DEFAULT_CHUNK_MAX_TOKENS,
    DEFAULT_CHUNK_MIN_TOKENS,
    DEFAULT_CHUNK_OVERLAP_TOKENS,
    DEFAULT_CHUNK_TARGET_TOKENS,
    DEFAULT_COLLECTION_NAME,
    DEFAULT_DENSE_MODEL,
    DEFAULT_RRF_K,
    DEFAULT_SPARSE_MODEL,
    DEFAULT_TOP_K_FINAL,
    DEFAULT_TOP_K_INITIAL,
)
from docsbot.core.types import AppEnv, LLMProviderName


class Settings(BaseSettings):
    """Typed application configuration backed by environment variables and `.env`."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "docsbot"
    app_env: AppEnv = AppEnv.DEVELOPMENT
    app_debug: bool = False
    log_level: str = "INFO"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    ui_port: int = 8501

    # Documentation source (public FastAPI docs)
    docs_source_repo_url: str = "https://github.com/fastapi/fastapi"
    docs_source_ref: str = ""
    docs_raw_dir: Path = Path("data/raw/fastapi_docs")
    docs_processed_dir: Path = Path("data/processed")
    docs_manifest_path: Path = Path("data/metadata/source_manifest.json")

    # Chunking & ingestion
    chunk_target_tokens: int = Field(default=DEFAULT_CHUNK_TARGET_TOKENS, ge=100, le=2000)
    chunk_min_tokens: int = Field(default=DEFAULT_CHUNK_MIN_TOKENS, ge=50, le=1500)
    chunk_max_tokens: int = Field(default=DEFAULT_CHUNK_MAX_TOKENS, ge=150, le=4000)
    chunk_overlap_tokens: int = Field(default=DEFAULT_CHUNK_OVERLAP_TOKENS, ge=0, le=500)

    # Embeddings, BM25 & reranker (local via FastEmbed)
    dense_embedding_model: str = DEFAULT_DENSE_MODEL
    sparse_embedding_model: str = DEFAULT_SPARSE_MODEL
    reranker_model: str = ""
    fastembed_cache_path: Path = Path("data/cache/fastembed")

    # Vector store (Qdrant)
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_grpc_port: int = 6334
    qdrant_api_key: str = ""
    qdrant_collection_name: str = DEFAULT_COLLECTION_NAME
    qdrant_use_https: bool = False

    # Retrieval parameters
    retrieval_top_k_initial: int = Field(default=DEFAULT_TOP_K_INITIAL, ge=1, le=100)
    retrieval_top_k_final: int = Field(default=DEFAULT_TOP_K_FINAL, ge=1, le=20)
    rrf_k: int = Field(default=DEFAULT_RRF_K, ge=1)
    min_relevance_score: float = Field(default=0.35, ge=0.0, le=1.0)

    # LLM providers (model names kept configurable — names & quotas change often)
    primary_llm_provider: LLMProviderName = LLMProviderName.GEMINI
    fallback_llm_provider: LLMProviderName = LLMProviderName.GROQ

    gemini_api_key: str = ""
    gemini_model: str = ""

    groq_api_key: str = ""
    groq_model: str = ""

    llm_temperature: float = Field(default=0.1, ge=0.0, le=2.0)
    llm_max_tokens: int = Field(default=1024, ge=64, le=8192)
    llm_timeout_seconds: int = Field(default=30, ge=5, le=120)
    llm_max_retries: int = Field(default=3, ge=0, le=10)
    llm_cache_enabled: bool = True
    llm_cache_dir: Path = Path("data/cache/llm_responses")

    # Agent & safety
    agent_max_steps: int = Field(default=DEFAULT_AGENT_MAX_STEPS, ge=1, le=10)
    agent_tool_parse_retries: int = Field(default=1, ge=0, le=3)
    require_draft_confirmation: bool = True
    strict_citation_verification: bool = True

    # Local storage (SQLite)
    sqlite_db_path: Path = Path("data/storage/sqlite/docsbot.db")

    # UI -> API connection
    api_base_url: str = "http://localhost:8000"

    @property
    def qdrant_url(self) -> str:
        """Build the HTTP(S) base URL for Qdrant."""
        scheme = "https" if self.qdrant_use_https else "http"
        return f"{scheme}://{self.qdrant_host}:{self.qdrant_port}"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings singleton for the current process."""
    return Settings()
