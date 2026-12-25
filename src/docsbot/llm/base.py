"""Abstract LLMProvider interface plus normalized request/response DTOs."""

from __future__ import annotations

from abc import ABC, abstractmethod

from pydantic import BaseModel, Field


class LLMRequest(BaseModel):
    """Normalized generation request passed into any provider adapter."""

    prompt: str
    system_instruction: str = ""
    max_tokens: int = Field(default=1024, ge=16, le=8192)
    temperature: float | None = Field(default=None, ge=0.0, le=2.0)


class LLMResponse(BaseModel):
    """Normalized generation response returned by the LLM gateway."""

    text: str
    provider: str
    model: str
    cached: bool = False
    latency_ms: float = 0.0
    input_tokens: int | None = None
    output_tokens: int | None = None


class LLMProvider(ABC):
    """Interface implemented by Gemini and Groq adapters."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Short identifier (e.g., `gemini`, `groq`)."""

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Configured model ID."""

    @abstractmethod
    def generate(self, request: LLMRequest) -> LLMResponse:
        """Generate a text completion for `request`."""
