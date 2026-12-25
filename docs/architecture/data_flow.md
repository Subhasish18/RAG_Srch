# Data Flow

## Offline Indexing Flow (Run Once per Docs Version)
1. `scripts/fetch_fastapi_docs.py` downloads public FastAPI English Markdown docs + referenced code examples and saves commit SHA + license to `data/metadata/source_manifest.json`.
2. `include_resolver.py` inlines referenced code files so examples are never missing.
3. `markdown_parser.py` parses structure using `markdown-it-py`.
4. `chunker.py` splits by heading (300–500 tokens) while keeping fenced code blocks intact and attaching file path, heading path, and section link.
5. `ids.py` generates deterministic chunk IDs to avoid duplicates on re-ingestion.
6. `embedder.py` computes dense + BM25 vectors locally via FastEmbed.
7. `indexer.py` upserts vectors and metadata payloads into Qdrant.

## Online Query Flow (Per Question)
1. Question enters via `ui/chat.py` → FastAPI `/api/v1/chat` (or `/ask` in Stage 1).
2. Agent loop (`max_steps = 4`) asks LLM via `docsbot.llm` router.
3. If `search_docs` is selected: hybrid dense + BM25 → RRF (top 20) → cross-encoder rerank (top 5).
4. Retrieved chunks are wrapped as **untrusted data**, never instructions.
5. Weak retrieval triggers refusal (`I couldn't find this`).
6. Answer citations are checked against the retrieved chunk ID allowlist before returning.
7. If `draft_issue` is proposed: return pending draft for **explicit user confirmation**; only write to SQLite after confirmation flag is verified in code.
