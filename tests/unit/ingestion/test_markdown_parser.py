"""Unit tests for markdown-it-py heading and code-fence extraction."""

from __future__ import annotations

import pytest

from docsbot.ingestion.markdown_parser import parse_markdown_sections, slugify_heading


@pytest.mark.unit
def test_slugify_heading() -> None:
    assert slugify_heading("First Steps with `FastAPI`!") == "first-steps-with-fastapi"
    assert slugify_heading("Using [Query](https://example.com) Params") == "using-query-params"


@pytest.mark.unit
def test_parse_markdown_sections_preserves_hierarchy_and_code() -> None:
    md = (
        "# Tutorial\n\n"
        "Intro paragraph.\n\n"
        "## Install\n\n"
        "Run pip:\n\n"
        "```bash\npip install fastapi\n```\n\n"
        "### Note\n\n"
        "Use a venv.\n"
    )
    sections = parse_markdown_sections(md)
    assert len(sections) == 3
    assert sections[0].heading_path == ["Tutorial"]
    assert sections[1].heading_path == ["Tutorial", "Install"]
    assert sections[1].blocks[1].is_code_block is True
    assert sections[2].heading_path == ["Tutorial", "Install", "Note"]
