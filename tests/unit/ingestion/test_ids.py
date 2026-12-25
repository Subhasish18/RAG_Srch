"""Unit tests for deterministic chunk ID stability across re-runs."""

from __future__ import annotations

import pytest

from docsbot.ingestion.ids import make_chunk_id, make_chunk_key


@pytest.mark.unit
def test_make_chunk_id_is_deterministic() -> None:
    a = make_chunk_id("tutorial/first-steps.md", 0, "hello world")
    b = make_chunk_id("tutorial/first-steps.md", 0, "hello world")
    c = make_chunk_id("tutorial/first-steps.md", 1, "hello world")
    d = make_chunk_id("tutorial/first-steps.md", 0, "changed text")
    assert a == b
    assert a != c
    assert a != d


@pytest.mark.unit
def test_make_chunk_key_strips_md_suffix() -> None:
    assert make_chunk_key("tutorial/first-steps.md", 2) == "tutorial/first-steps#2"
