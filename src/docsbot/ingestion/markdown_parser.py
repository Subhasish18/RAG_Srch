"""Parse Markdown AST using markdown-it-py to preserve headings and code blocks."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, field

from markdown_it import MarkdownIt

_SLUG_CLEAN_RE = re.compile(r"[^\w\s-]")
_SLUG_DASH_RE = re.compile(r"[-\s]+")
_MD_PARSER = MarkdownIt("commonmark", {"breaks": False, "html": True}).enable("table")


@dataclass(slots=True)
class MarkdownBlock:
    """An atomic Markdown unit (paragraph, list, code fence, table, etc.)."""

    text: str
    is_code_block: bool = False


@dataclass(slots=True)
class MarkdownSection:
    """A section scoped under a single heading with its breadcrumb path and blocks."""

    heading: str
    level: int
    heading_path: list[str] = field(default_factory=list)
    anchor: str = ""
    blocks: list[MarkdownBlock] = field(default_factory=list)


def slugify_heading(heading: str) -> str:
    """Create a URL anchor slug compatible with MkDocs/Material for MkDocs."""
    cleaned = re.sub(r"`([^`]*)`", r"\1", heading.strip().lower())
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
    cleaned = _SLUG_CLEAN_RE.sub("", cleaned)
    return _SLUG_DASH_RE.sub("-", cleaned).strip("-")


def _extract_source_slice(lines: list[str], token_map: Sequence[int] | None) -> str:
    """Slice original Markdown lines using markdown-it token line map."""
    if token_map is None or len(token_map) < 2:
        return ""
    start, end = token_map[0], token_map[1]
    return "\n".join(lines[start:end]).strip()


def parse_markdown_sections(
    markdown_text: str, default_heading: str = "Introduction"
) -> list[MarkdownSection]:
    """Parse Markdown into heading-scoped sections without splitting code fences."""
    if not markdown_text.strip():
        return []

    lines = markdown_text.splitlines()
    tokens = _MD_PARSER.parse(markdown_text)

    sections: list[MarkdownSection] = []
    heading_stack: list[tuple[int, str]] = []
    current = MarkdownSection(
        heading=default_heading,
        level=1,
        heading_path=[default_heading],
        anchor="",
    )

    idx = 0
    while idx < len(tokens):
        tok = tokens[idx]

        # Skip container nesting internals — slice directly from top-level token maps
        if tok.level != 0:
            idx += 1
            continue

        if tok.type == "heading_open":
            level = int(tok.tag[1]) if len(tok.tag) == 2 and tok.tag[1].isdigit() else 1
            heading_text = (
                tokens[idx + 1].content.strip() if idx + 1 < len(tokens) else default_heading
            )

            if current.blocks:
                sections.append(current)

            while heading_stack and heading_stack[-1][0] >= level:
                heading_stack.pop()
            heading_stack.append((level, heading_text))

            current = MarkdownSection(
                heading=heading_text,
                level=level,
                heading_path=[h for _, h in heading_stack],
                anchor=slugify_heading(heading_text),
            )
            # Advance past heading_open, inline, heading_close
            idx += 3
            continue

        if tok.type in {"fence", "code_block"}:
            block_text = _extract_source_slice(lines, tok.map)
            if block_text:
                current.blocks.append(MarkdownBlock(text=block_text, is_code_block=True))
            idx += 1
            continue

        # Handle paired block tokens (paragraph, bullet_list, ordered_list, blockquote, table)
        if tok.nesting == 1:
            depth = 1
            end_idx = idx + 1
            while end_idx < len(tokens) and depth > 0:
                depth += tokens[end_idx].nesting
                end_idx += 1
            block_text = _extract_source_slice(lines, tok.map)
            if block_text:
                current.blocks.append(MarkdownBlock(text=block_text, is_code_block=False))
            idx = end_idx
            continue

        # Standalone tokens (html_block, hr, etc.)
        if tok.type == "html_block":
            block_text = _extract_source_slice(lines, tok.map)
            if block_text:
                current.blocks.append(MarkdownBlock(text=block_text, is_code_block=False))

        idx += 1

    if current.blocks:
        sections.append(current)

    return sections
