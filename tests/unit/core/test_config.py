"""Unit tests for Settings loading and defaults."""

from __future__ import annotations

import pytest

from docsbot.core.config import Settings
from docsbot.core.logging import redact_secrets


@pytest.mark.unit
def test_settings_qdrant_url_default() -> None:
    s = Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.qdrant_url == "http://localhost:6333"
    assert s.chunk_min_tokens == 300
    assert s.chunk_max_tokens == 500
    assert s.agent_max_steps == 4


@pytest.mark.unit
def test_settings_qdrant_url_https() -> None:
    s = Settings(
        _env_file=None, qdrant_host="qdrant.example.com", qdrant_port=6333, qdrant_use_https=True
    )  # type: ignore[call-arg]
    assert s.qdrant_url == "https://qdrant.example.com:6333"


@pytest.mark.unit
def test_redact_secrets_masks_api_keys() -> None:
    fake_google = "AIza" + "x" * 28  # Avoid triggering gitleaks literal pattern
    fake_groq = "gsk_" + "y" * 28
    raw = f"key={fake_google} and {fake_groq}"
    masked = redact_secrets(raw)
    assert "AIza" not in masked
    assert "gsk_" not in masked
    assert "[REDACTED]" in masked
