"""Unit tests for deterministic LLM response caching."""

from __future__ import annotations

from pathlib import Path

import pytest

from docsbot.llm.base import LLMRequest, LLMResponse
from docsbot.llm.cache import FileResponseCache


@pytest.mark.unit
def test_file_response_cache_round_trip(tmp_path: Path) -> None:
    cache = FileResponseCache(tmp_path, enabled=True)
    req = LLMRequest(prompt="What is FastAPI?", system_instruction="Be concise.")
    key = cache.build_key("gemini", "gemini-3.5-flash-lite", req)
    assert cache.get(key) is None

    resp = LLMResponse(
        text="A Python web framework.", provider="gemini", model="gemini-3.5-flash-lite"
    )
    cache.set(key, resp)
    hit = cache.get(key)
    assert hit is not None
    assert hit.cached is True
    assert hit.text == "A Python web framework."
