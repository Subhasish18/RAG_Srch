"""Gemini Flash-Lite free-tier adapter.

Note: send only public FastAPI docs; Gemini's free tier uses content to improve Google products.
Also note: `gemini-3.5-flash-lite` ignores custom temperature/top_p/top_k and rejects penalties.
"""

from __future__ import annotations

import logging
import time

from google import genai
from google.genai import types

from docsbot.core.config import Settings
from docsbot.core.exceptions import ConfigurationError, LLMProviderError, RateLimitError
from docsbot.llm.base import LLMProvider, LLMRequest, LLMResponse
from docsbot.llm.cache import FileResponseCache
from docsbot.llm.retry import call_with_rate_limit_retry

logger = logging.getLogger(__name__)


def _is_rate_limit_error(exc: Exception) -> bool:
    """Detect HTTP 429 / quota errors across google-genai exception types."""
    msg = str(exc).upper()
    return "429" in msg or "RESOURCE_EXHAUSTED" in msg or "RATE LIMIT" in msg or "QUOTA" in msg


class GeminiClient(LLMProvider):
    """Adapter calling Gemini via the official `google-genai` SDK."""

    def __init__(self, settings: Settings, cache: FileResponseCache | None = None) -> None:
        if not settings.gemini_api_key:
            raise ConfigurationError("GEMINI_API_KEY is not set in .env.")
        if not settings.gemini_model:
            raise ConfigurationError(
                "GEMINI_MODEL is not set in .env (e.g., gemini-3.5-flash-lite)."
            )
        self._settings = settings
        self._model = settings.gemini_model
        self._client = genai.Client(api_key=settings.gemini_api_key)
        self._cache = cache or FileResponseCache(
            cache_dir=settings.llm_cache_dir,
            enabled=settings.llm_cache_enabled,
        )

    @property
    def provider_name(self) -> str:
        return "gemini"

    @property
    def model_name(self) -> str:
        return self._model

    def _build_config(self, request: LLMRequest) -> types.GenerateContentConfig:
        """Build GenerateContentConfig safely across Gemini model generations."""
        kwargs: dict[str, object] = {
            "max_output_tokens": request.max_tokens,
        }
        if request.system_instruction:
            kwargs["system_instruction"] = request.system_instruction

        # Gemini 3.5 Flash-Lite ignores custom temperature/top_p/top_k.
        if request.temperature is not None and "3.5-flash-lite" not in self._model.lower():
            kwargs["temperature"] = request.temperature

        return types.GenerateContentConfig(**kwargs)  # type: ignore[arg-type]

    def generate(self, request: LLMRequest) -> LLMResponse:
        """Call Gemini with caching and exponential backoff on HTTP 429."""
        cache_key = self._cache.build_key(self.provider_name, self._model, request)
        cached = self._cache.get(cache_key)
        if cached is not None:
            logger.debug("LLM cache hit (gemini/%s)", self._model)
            return cached

        config = self._build_config(request)

        def _invoke() -> LLMResponse:
            started = time.perf_counter()
            try:
                resp = self._client.models.generate_content(
                    model=self._model,
                    contents=request.prompt,
                    config=config,
                )
            except Exception as exc:
                if _is_rate_limit_error(exc):
                    raise RateLimitError(f"Gemini rate limit hit: {exc}") from exc
                raise LLMProviderError(f"Gemini call failed ({self._model}): {exc}") from exc

            elapsed_ms = (time.perf_counter() - started) * 1000.0
            usage = getattr(resp, "usage_metadata", None)
            text = (getattr(resp, "text", None) or "").strip()
            return LLMResponse(
                text=text,
                provider=self.provider_name,
                model=self._model,
                cached=False,
                latency_ms=round(elapsed_ms, 2),
                input_tokens=getattr(usage, "prompt_token_count", None) if usage else None,
                output_tokens=getattr(usage, "candidates_token_count", None) if usage else None,
            )

        response = call_with_rate_limit_retry(
            _invoke,
            max_retries=self._settings.llm_max_retries,
        )
        self._cache.set(cache_key, response)
        return response
