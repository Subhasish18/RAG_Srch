"""Resolve FastAPI documentation code-include directives inline.

Supports both modern FastAPI syntax:
    {* ../../docs_src/first_steps/tutorial001.py hl[1,3:5] *}
and legacy markdown-include syntax:
    {!> ../../../docs_src/first_steps/tutorial001.py !}
    {!../../../docs_src/first_steps/tutorial001.py!}

Leaves directives untouched inside fenced code blocks and prevents path traversal
outside the configured FastAPI raw directory.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

from docsbot.schemas.document import DocumentPage

logger = logging.getLogger(__name__)

# Modern FastAPI `{* path/to/file.py ... *}` directive
_STAR_INCLUDE_RE = re.compile(r"^\{\*\s+([^\s\}]+)(?:[^}]*?)\*\}\s*$")
# Legacy `{!> path/to/file.py !}` or `{!path/to/file.py!}` directive
_BANG_INCLUDE_RE = re.compile(r"^\{!>?\s*([^\s!\}]+)\s*!\}\s*$")
_FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")

_LANG_BY_SUFFIX: dict[str, str] = {
    ".py": "python",
    ".pyi": "python",
    ".sh": "bash",
    ".bash": "bash",
    ".console": "console",
    ".yml": "yaml",
    ".yaml": "yaml",
    ".json": "json",
    ".toml": "toml",
    ".dockerfile": "dockerfile",
    ".html": "html",
    ".js": "javascript",
    ".ts": "typescript",
    ".css": "css",
    ".sql": "sql",
    ".txt": "text",
    ".env": "dotenv",
}


def _language_for_path(file_path: Path) -> str:
    """Pick a Markdown code fence language tag from filename/suffix."""
    if file_path.name.lower() == "dockerfile":
        return "dockerfile"
    return _LANG_BY_SUFFIX.get(file_path.suffix.lower(), "")


def _format_code_fence(code: str, language: str) -> str:
    """Wrap included source text in a fence that cannot collide with inner backticks."""
    fence = "````" if "```" in code else "```"
    body = code.rstrip("\n")
    return f"{fence}{language}\n{body}\n{fence}"


def _resolve_include_path(source_file: Path, rel_target: str, repo_root: Path) -> Path | None:
    """Resolve an include path safely within `repo_root`."""
    resolved_root = repo_root.resolve()
    candidate = (source_file.parent / rel_target).resolve()
    try:
        candidate.relative_to(resolved_root)
    except ValueError:
        logger.warning("Blocked include path outside raw docs root: %s", rel_target)
        return None
    if candidate.is_file():
        return candidate

    # Fallback: some FastAPI includes resolve relative to repo_root/docs/en/docs
    alt = (resolved_root / rel_target.lstrip("/")).resolve()
    try:
        alt.relative_to(resolved_root)
    except ValueError:
        return None
    return alt if alt.is_file() else None


def resolve_includes_in_text(
    text: str,
    source_file: Path,
    repo_root: Path,
) -> tuple[str, int, list[str]]:
    """Inline code-include directives found outside fenced code blocks.

    Returns:
        (resolved_text, resolved_count, missing_relative_targets)
    """
    lines = text.splitlines()
    output: list[str] = []
    resolved_count = 0
    missing: list[str] = []
    active_fence: str | None = None

    for line in lines:
        fence_match = _FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            if active_fence is None:
                active_fence = marker
            elif line.lstrip().startswith(active_fence[0] * len(active_fence)):
                active_fence = None
            output.append(line)
            continue

        if active_fence is not None:
            output.append(line)
            continue

        stripped = line.strip()
        include_match = _STAR_INCLUDE_RE.match(stripped) or _BANG_INCLUDE_RE.match(stripped)
        if not include_match:
            output.append(line)
            continue

        rel_target = include_match.group(1)
        target_path = _resolve_include_path(source_file, rel_target, repo_root)
        if target_path is None:
            missing.append(rel_target)
            output.append(line)
            continue

        code = target_path.read_text(encoding="utf-8", errors="replace")
        lang = _language_for_path(target_path)
        output.append(_format_code_fence(code, lang))
        resolved_count += 1

    return "\n".join(output) + ("\n" if text.endswith("\n") else ""), resolved_count, missing


def resolve_page_includes(page: DocumentPage, repo_root: Path) -> DocumentPage:
    """Resolve all code-include directives on a DocumentPage."""
    resolved_text, count, missing = resolve_includes_in_text(
        page.raw_content,
        source_file=page.source_path,
        repo_root=repo_root,
    )
    if missing:
        logger.debug(
            "Page %s has %d unresolved includes: %s", page.relative_path, len(missing), missing[:3]
        )
    return page.model_copy(
        update={
            "resolved_content": resolved_text,
            "includes_resolved": count,
            "includes_missing": missing,
        }
    )
