# System Overview

Documents are indexed once; each developer question then flows through a bounded agent loop that searches, verifies citations, declines when evidence is weak, asks for detail, or proposes a confirmed local GitHub issue draft.

```mermaid
flowchart LR
  Docs["FastAPI docs (public Markdown + code includes)"] --> Ingest["Ingestion Pipeline (read, resolve, chunk, embed)"]
  Ingest --> Qdrant["Qdrant (dense + BM25 vectors)"]
  User["Developer Question (Streamlit UI / FastAPI)"] --> Agent["Agent Loop (max 4 steps, LLM)"]
  Agent --> Search["search_docs (hybrid RRF + rerank)"]
  Search --> Qdrant
  Agent --> Draft["draft_issue (code-enforced confirmation)"]
  Draft --> SQLite["SQLite (local issue drafts)"]
  Agent --> Citations["Citation Verifier & Safety Checks"]
  Citations --> Reply["Reply (cited answer / follow-up / refusal)"]
```

## Module Responsibilities

| Layer | Package | Responsibility |
| --- | --- | --- |
| Ingestion | `src/docsbot/ingestion/` | Resolve code includes, heading-aware chunking (300–500 tokens, intact code blocks), deterministic IDs, local embeddings |
| Retrieval | `src/docsbot/retrieval/` | Dense (`BAAI/bge-small-en-v1.5`), BM25 (`Qdrant/bm25`), RRF fusion, cross-encoder reranking (20 → 5) |
| LLM Gateway | `src/docsbot/llm/` | Sole provider layer (Gemini primary, Groq fallback, 429 retry/backoff, local cache) |
| Agent & Tools | `src/docsbot/agent/`, `src/docsbot/tools/` | Manual loop (max 4 steps), Pydantic argument validation, `search_docs` & `draft_issue` only |
| Citations & Safety | `src/docsbot/citations/`, `src/docsbot/safety/` | Chunk-ID allowlist verification, weak-retrieval refusal, injection defense, confirmation gate |
| Storage | `src/docsbot/storage/` | SQLite drafts, optional cache, Stage 5 user feedback |
| API & UI | `src/docsbot/api/`, `ui/` | FastAPI endpoints (`/ask`, `/chat`, `/drafts`, `/health`) + Streamlit chat interface |
