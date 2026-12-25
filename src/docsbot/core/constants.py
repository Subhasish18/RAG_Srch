"""Project-wide constants (max agent steps, default chunk sizes, tool names, etc.)."""

from __future__ import annotations

DEFAULT_COLLECTION_NAME = "fastapi_docs_v1"
DEFAULT_DENSE_MODEL = "BAAI/bge-small-en-v1.5"
DEFAULT_SPARSE_MODEL = "Qdrant/bm25"

# Chunking targets (tokens) from the project plan
DEFAULT_CHUNK_MIN_TOKENS = 300
DEFAULT_CHUNK_TARGET_TOKENS = 400
DEFAULT_CHUNK_MAX_TOKENS = 500
DEFAULT_CHUNK_OVERLAP_TOKENS = 50

# Retrieval defaults
DEFAULT_TOP_K_INITIAL = 20
DEFAULT_TOP_K_FINAL = 5
DEFAULT_RRF_K = 60

# Agent v1 constraints (strictly two tools, capped at 4 steps)
TOOL_SEARCH_DOCS = "search_docs"
TOOL_DRAFT_ISSUE = "draft_issue"
ALLOWED_V1_TOOLS: frozenset[str] = frozenset({TOOL_SEARCH_DOCS, TOOL_DRAFT_ISSUE})
DEFAULT_AGENT_MAX_STEPS = 4

# Canonical base URL for FastAPI English docs anchor links
FASTAPI_DOCS_BASE_URL = "https://fastapi.tiangolo.com"

# Standardized refusal message when retrieval is weak or insufficient
REFUSAL_MESSAGE = (
    "I couldn't find this in the indexed FastAPI documentation. "
    "Try rephrasing with more detail, or let me know if you'd like to draft a local issue."
)
