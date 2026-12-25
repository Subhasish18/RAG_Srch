"""Local deterministic response cache to protect free-tier daily quotas during testing."""

from __future__ import annotations

import hashlib
import json
import logging
from pathlib import Path

from docsbot.llm.base import LLMRequest, LLMResponse

logger = logging.getLogger(__name__)


class FileResponseCache:
    """Simple JSON file cache keyed by provider, model, system prompt, and user prompt."""

    def __init__(self, cache_dir: Path, enabled: bool = True) -> None:
        self._cache_dir = cache_dir
        self._enabled = enabled
        if self._enabled:
            self._cache_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def build_key(provider: str, model: str, request: LLMRequest) -> str:
        """Compute a stable SHA-256 cache key for an LLM request."""
        payload = json.dumps(
            {
                "provider": provider,
                "model": model,
                "system_instruction": request.system_instruction,
                "prompt": request.prompt,
                "max_tokens": request.max_tokens,
            },
            sort_keys=True,
            ensure_ascii=False,
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def get(self, key: str) -> LLMResponse | None:
        """Return a cached LLMResponse if present and enabled."""
        if not self._enabled:
            return None
        path = self._cache_dir / f"{key}.json"
        if not path.exists():
            return None
        try:
            cached = LLMResponse.model_validate_json(path.read_text(encoding="utf-8"))
            return cached.model_copy(update={"cached": True, "latency_ms": 0.0})
        except Exception as exc:
            logger.warning("Ignoring corrupt LLM cache entry %s: %s", path.name, exc)
            return None

    def set(self, key: str, response: LLMResponse) -> None:
        """Persist an LLMResponse locally."""
        if not self._enabled:
            return
        path = self._cache_dir / f"{key}.json"
        path.write_text(response.model_dump_json(indent=2), encoding="utf-8")
