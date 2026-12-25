"""Convenience wrapper invoking the full Stage 1 ingestion pipeline into Qdrant."""

from __future__ import annotations

from docsbot.ingestion.pipeline import cli_main

if __name__ == "__main__":
    cli_main()
