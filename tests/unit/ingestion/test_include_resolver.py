"""Unit tests for resolving external FastAPI code example includes."""

from __future__ import annotations

from pathlib import Path

import pytest

from docsbot.ingestion.include_resolver import resolve_includes_in_text


@pytest.mark.unit
def test_resolves_star_and_legacy_includes(tmp_path: Path) -> None:
    doc_dir = tmp_path / "docs" / "en" / "docs" / "tutorial"
    src_dir = tmp_path / "docs_src" / "first_steps"
    doc_dir.mkdir(parents=True)
    src_dir.mkdir(parents=True)

    snippet = src_dir / "tutorial001.py"
    snippet.write_text("from fastapi import FastAPI\n\napp = FastAPI()\n", encoding="utf-8")

    md_file = doc_dir / "first-steps.md"
    raw = (
        "# First Steps\n\n"
        "{* ../../../../docs_src/first_steps/tutorial001.py hl[1] *}\n\n"
        "{!> ../../../../docs_src/first_steps/tutorial001.py !}\n"
    )
    resolved, count, missing = resolve_includes_in_text(raw, md_file, tmp_path)
    assert count == 2
    assert missing == []
    assert "```python\nfrom fastapi import FastAPI" in resolved


@pytest.mark.unit
def test_ignores_directives_inside_code_fence(tmp_path: Path) -> None:
    md_file = tmp_path / "docs" / "en" / "docs" / "page.md"
    md_file.parent.mkdir(parents=True)
    raw = "```markdown\n{* ../../docs_src/foo.py *}\n```\n"
    resolved, count, missing = resolve_includes_in_text(raw, md_file, tmp_path)
    assert count == 0
    assert missing == []
    assert resolved == raw


@pytest.mark.unit
def test_blocks_path_traversal_outside_root(tmp_path: Path) -> None:
    md_file = tmp_path / "docs" / "page.md"
    md_file.parent.mkdir(parents=True)
    raw = "{* ../../../../../etc/passwd *}\n"
    resolved, count, missing = resolve_includes_in_text(raw, md_file, tmp_path)
    assert count == 0
    assert missing == ["../../../../../etc/passwd"]
    assert resolved == raw
