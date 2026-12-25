"""Domain exception hierarchy for DocsBot."""

from __future__ import annotations


class DocsBotError(Exception):
    """Base exception for all domain-specific DocsBot errors."""


class ConfigurationError(DocsBotError):
    """Raised when required configuration or API keys are missing or invalid."""


class IngestionError(DocsBotError):
    """Raised when fetching, parsing, resolving includes, chunking, or indexing fails."""


class RetrievalError(DocsBotError):
    """Raised when Qdrant queries or embedding generation fail."""


class LLMProviderError(DocsBotError):
    """Raised when an LLM provider call fails (non-rate-limit or exhausted retries)."""


class RateLimitError(LLMProviderError):
    """Raised when an LLM provider returns HTTP 429 or exhausts rate-limit quota."""


class ToolValidationError(DocsBotError):
    """Raised when model-generated tool arguments fail Pydantic validation."""


class ConfirmationRequiredError(DocsBotError):
    """Raised when persisting an issue draft is attempted without explicit confirmation."""


class CitationError(DocsBotError):
    """Raised when answer citations reference unretrieved or invalid chunk IDs."""
