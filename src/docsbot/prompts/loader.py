"""Load versioned Markdown prompt templates from the `docsbot.prompts` package."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

_PROMPTS_DIR = Path(__file__).parent


@lru_cache(maxsize=16)
def load_prompt(name: str) -> str:
    """Load a Markdown prompt file by stem or filename (e.g., `rag_answer`)."""
    filename = name if name.endswith(".md") else f"{name}.md"
    path = _PROMPTS_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f"Prompt template not found: {path}")
    return path.read_text(encoding="utf-8").strip()
