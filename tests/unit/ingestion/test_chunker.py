"""Unit tests ensuring code blocks are never split and headings stay attached."""

from __future__ import annotations

from pathlib import Path

import pytest

from docsbot.ingestion.chunker import chunk_document_page
from docsbot.schemas.document import DocumentPage


@pytest.mark.unit
def test_never_splits_inside_large_code_block() -> None:
    big_code = "\n".join(f"def endpoint_{i}(): return {{'id': {i}}}" for i in range(80))
    md = (
        "# Large Example\n\n"
        "Here is a long example:\n\n"
        f"```python\n{big_code}\n```\n\n"
        "End paragraph.\n"
    )
    page = DocumentPage(
        relative_path="tutorial/big.md",
        source_path=Path("tutorial/big.md"),
        raw_content=md,
        section_base_url="https://fastapi.tiangolo.com/tutorial/big/",
    )
    chunks = chunk_document_page(page, commit_sha="abc123", min_tokens=50, max_tokens=150)

    code_chunks = [c for c in chunks if c.has_code_block]
    assert len(code_chunks) == 1
    assert "def endpoint_0()" in code_chunks[0].text
    assert "def endpoint_79()" in code_chunks[0].text
    assert code_chunks[0].text.startswith("## Large Example")
    assert code_chunks[0].section_url == "https://fastapi.tiangolo.com/tutorial/big/#large-example"
    assert code_chunks[0].commit_sha == "abc123"


@pytest.mark.unit
def test_headings_attached_to_split_prose_chunks() -> None:
    para = "FastAPI validates incoming data using Pydantic models and generates OpenAPI schemas. "
    md = f"# Validation\n\n{para * 30}\n"
    page = DocumentPage(
        relative_path="tutorial/val.md",
        source_path=Path("tutorial/val.md"),
        raw_content=md,
        section_base_url="https://fastapi.tiangolo.com/tutorial/val/",
    )
    chunks = chunk_document_page(page, min_tokens=60, max_tokens=150)
    assert len(chunks) >= 2
    assert all(c.text.startswith("## Validation") for c in chunks)
    assert all(c.file_path == "tutorial/val.md" for c in chunks)
