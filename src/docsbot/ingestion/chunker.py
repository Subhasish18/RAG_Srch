"""Heading-aware chunker targeting 300-500 tokens.

Rules:
- Never split inside fenced code blocks.
- Keep section headings attached to every chunk from that section.
- Record file path, heading breadcrumb, and canonical section anchor link on every chunk.
"""

from __future__ import annotations

import logging
import re
from functools import lru_cache
from typing import Any

from docsbot.core.constants import (
    DEFAULT_CHUNK_MAX_TOKENS,
    DEFAULT_CHUNK_MIN_TOKENS,
    DEFAULT_CHUNK_OVERLAP_TOKENS,
)
from docsbot.ingestion.ids import make_chunk_id, make_chunk_key
from docsbot.ingestion.markdown_parser import (
    MarkdownBlock,
    MarkdownSection,
    parse_markdown_sections,
)
from docsbot.schemas.chunk import DocChunk
from docsbot.schemas.document import DocumentPage

logger = logging.getLogger(__name__)
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
_FALLBACK_TOKEN_RE = re.compile(r"\w+|[^\w\s]")


@lru_cache(maxsize=1)
def _get_encoding() -> Any | None:
    """Lazily load tiktoken `cl100k_base`; return None if offline/unavailable."""
    try:
        import tiktoken

        return tiktoken.get_encoding("cl100k_base")
    except Exception as exc:
        logger.debug("tiktoken encoding unavailable (%s); using heuristic token counter.", exc)
        return None


def count_tokens(text: str) -> int:
    """Count tokens using tiktoken `cl100k_base`, falling back to a heuristic offline."""
    if not text:
        return 0
    enc = _get_encoding()
    if enc is not None:
        return len(enc.encode(text, disallowed_special=()))
    return max(len(_FALLBACK_TOKEN_RE.findall(text)), (len(text) + 3) // 4)


def _split_prose_block(text: str, max_tokens: int) -> list[str]:
    """Split an oversized non-code prose block on sentence boundaries."""
    if count_tokens(text) <= max_tokens:
        return [text]

    sentences = _SENTENCE_SPLIT_RE.split(text)
    parts: list[str] = []
    current: list[str] = []
    current_tokens = 0

    for sent in sentences:
        sent_tokens = count_tokens(sent)
        if current and current_tokens + sent_tokens > max_tokens:
            parts.append(" ".join(current).strip())
            current = [sent]
            current_tokens = sent_tokens
        else:
            current.append(sent)
            current_tokens += sent_tokens

    if current:
        parts.append(" ".join(current).strip())

    # If a single sentence is still longer than max_tokens, fall back to token/char slicing
    enc = _get_encoding()
    final: list[str] = []
    for part in parts:
        if count_tokens(part) <= max_tokens:
            final.append(part)
        elif enc is not None:
            toks = enc.encode(part, disallowed_special=())
            for start in range(0, len(toks), max_tokens):
                final.append(enc.decode(toks[start : start + max_tokens]).strip())
        else:
            step = max(max_tokens * 3, 100)
            for start in range(0, len(part), step):
                final.append(part[start : start + step].strip())
    return [p for p in final if p]


def _format_chunk_text(heading_path: list[str], blocks: list[MarkdownBlock]) -> str:
    """Attach heading breadcrumb header so retrieved chunks carry section context."""
    breadcrumb = " > ".join(heading_path) if heading_path else ""
    body = "\n\n".join(b.text for b in blocks).strip()
    if breadcrumb:
        return f"## {breadcrumb}\n\n{body}"
    return body


def chunk_section(
    section: MarkdownSection,
    max_tokens: int = DEFAULT_CHUNK_MAX_TOKENS,
    min_tokens: int = DEFAULT_CHUNK_MIN_TOKENS,
    overlap_tokens: int = DEFAULT_CHUNK_OVERLAP_TOKENS,
) -> list[tuple[str, int, bool]]:
    """Pack a section's atomic blocks into chunks without ever splitting code blocks.

    Returns list of (chunk_text, token_count, has_code_block).
    """
    expanded_blocks: list[MarkdownBlock] = []
    for block in section.blocks:
        if block.is_code_block:
            # Never split inside a fenced code block
            expanded_blocks.append(block)
        elif count_tokens(block.text) > max_tokens:
            for piece in _split_prose_block(block.text, max_tokens=max_tokens):
                expanded_blocks.append(MarkdownBlock(text=piece, is_code_block=False))
        else:
            expanded_blocks.append(block)

    header_tokens = count_tokens(" > ".join(section.heading_path)) + 4
    budget = max(max_tokens - header_tokens, 80)

    chunks_blocks: list[list[MarkdownBlock]] = []
    current: list[MarkdownBlock] = []
    current_tokens = 0

    for block in expanded_blocks:
        block_tokens = count_tokens(block.text)
        if current and current_tokens + block_tokens > budget:
            chunks_blocks.append(current)
            # Carry over one short prose block for continuity if it fits within overlap_tokens
            carry: list[MarkdownBlock] = []
            carry_tokens = 0
            if (
                overlap_tokens > 0
                and not current[-1].is_code_block
                and count_tokens(current[-1].text) <= overlap_tokens
                and block_tokens + count_tokens(current[-1].text) <= budget
            ):
                carry = [current[-1]]
                carry_tokens = count_tokens(current[-1].text)
            current = [*carry, block]
            current_tokens = carry_tokens + block_tokens
        else:
            current.append(block)
            current_tokens += block_tokens

    if current:
        # Merge trailing tiny prose-only fragment if it fits safely
        if (
            chunks_blocks
            and current_tokens < min_tokens // 2
            and not any(b.is_code_block for b in current)
            and count_tokens(_format_chunk_text(section.heading_path, chunks_blocks[-1]))
            + current_tokens
            <= max_tokens + 60
        ):
            chunks_blocks[-1].extend(current)
        else:
            chunks_blocks.append(current)

    results: list[tuple[str, int, bool]] = []
    for block_group in chunks_blocks:
        text = _format_chunk_text(section.heading_path, block_group)
        toks = count_tokens(text)
        has_code = any(b.is_code_block for b in block_group)
        results.append((text, toks, has_code))
    return results


def chunk_document_page(
    page: DocumentPage,
    commit_sha: str = "",
    min_tokens: int = DEFAULT_CHUNK_MIN_TOKENS,
    max_tokens: int = DEFAULT_CHUNK_MAX_TOKENS,
    overlap_tokens: int = DEFAULT_CHUNK_OVERLAP_TOKENS,
) -> list[DocChunk]:
    """Chunk an entire resolved DocumentPage into DocChunk models."""
    content = page.resolved_content or page.raw_content
    default_title = page.relative_path.removesuffix(".md").replace("/", " / ")
    sections = parse_markdown_sections(content, default_heading=default_title)

    chunks: list[DocChunk] = []
    chunk_index = 0
    for section in sections:
        section_url = (
            f"{page.section_base_url}#{section.anchor}" if section.anchor else page.section_base_url
        )
        for text, token_count, has_code in chunk_section(
            section,
            max_tokens=max_tokens,
            min_tokens=min_tokens,
            overlap_tokens=overlap_tokens,
        ):
            chunks.append(
                DocChunk(
                    id=make_chunk_id(page.relative_path, chunk_index, text),
                    chunk_key=make_chunk_key(page.relative_path, chunk_index),
                    file_path=page.relative_path,
                    heading=section.heading,
                    heading_path=section.heading_path,
                    section_anchor=section.anchor,
                    section_url=section_url,
                    chunk_index=chunk_index,
                    token_count=token_count,
                    text=text,
                    has_code_block=has_code,
                    commit_sha=commit_sha,
                )
            )
            chunk_index += 1

    return chunks
