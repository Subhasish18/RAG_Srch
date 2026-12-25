# Ingestion Guide (Stage 1)

1. Verify FastAPI license and record the exact Git commit SHA in `data/metadata/source_manifest.json`.
2. Resolve included external code example files before chunking so examples are not lost.
3. Split by headings targeting **300–500 tokens**; never split inside fenced code blocks.
4. Attach file path, heading path, and canonical section anchor URL to every chunk.
5. Generate deterministic IDs (`file_path + page + chunk_index + content_hash`) so re-runs stay idempotent.
6. Always **inspect sample retrieved chunks** before tuning prompts when answers look wrong.
