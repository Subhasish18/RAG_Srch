"""Unit tests for HTTP 429 exponential backoff retries."""

from __future__ import annotations

import pytest

from docsbot.core.exceptions import LLMProviderError, RateLimitError
from docsbot.llm.retry import call_with_rate_limit_retry


@pytest.mark.unit
def test_retries_on_rate_limit_then_succeeds() -> None:
    attempts = 0

    def flaky() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise RateLimitError("429")
        return "ok"

    result = call_with_rate_limit_retry(
        flaky, max_retries=3, min_wait_seconds=0.01, max_wait_seconds=0.02
    )
    assert result == "ok"
    assert attempts == 3


@pytest.mark.unit
def test_does_not_retry_non_rate_limit_error() -> None:
    attempts = 0

    def broken() -> str:
        nonlocal attempts
        attempts += 1
        raise LLMProviderError("bad request")

    with pytest.raises(LLMProviderError):
        call_with_rate_limit_retry(
            broken, max_retries=3, min_wait_seconds=0.01, max_wait_seconds=0.02
        )
    assert attempts == 1
