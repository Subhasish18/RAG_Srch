# Architecture Decision Records (ADRs)

Lightweight records documenting key design choices from the project plan.

| ADR | Decision | Status |
| --- | --- | --- |
| [0001](0001-use-qdrant-hybrid-search.md) | Use Qdrant with dense + BM25 hybrid search and RRF | Accepted |
| [0002](0002-fastembed-local-models.md) | Run embeddings, BM25, and reranker locally via FastEmbed | Accepted |
| [0003](0003-manual-agent-loop.md) | Implement the agent loop manually (max 4 steps, 2 tools) | Accepted |
| [0004](0004-sqlite-local-drafts.md) | Store GitHub issue drafts locally in SQLite (never post) | Accepted |
| [0005](0005-gemini-with-groq-fallback.md) | Use Gemini Flash-Lite free tier with Groq backup behind one gateway | Accepted |
| [0006](0006-code-enforced-confirmation.md) | Enforce issue draft confirmation in application code, not prompts | Accepted |
