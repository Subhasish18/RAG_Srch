"""Exponential backoff retry policy for HTTP 429 rate limits and transient errors."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import TypeVar

from tenacity import (
    before_sleep_log,
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from docsbot.core.exceptions import RateLimitError

logger = logging.getLogger(__name__)
T = TypeVar("T")


def call_with_rate_limit_retry(
    func: Callable[[], T],
    max_retries: int = 3,
    min_wait_seconds: float = 1.0,
    max_wait_seconds: float = 16.0,
) -> T:
    """Invoke `func`, retrying only on RateLimitError with exponential backoff."""
    attempts = max(1, max_retries + 1)

    @retry(
        reraise=True,
        stop=stop_after_attempt(attempts),
        wait=wait_exponential(
            multiplier=min_wait_seconds, min=min_wait_seconds, max=max_wait_seconds
        ),
        retry=retry_if_exception_type(RateLimitError),
        before_sleep=before_sleep_log(logger, logging.WARNING),
    )
    def _run() -> T:
        return func()

    return _run()
