# ADR 0001: Use Qdrant with Dense + BM25 Hybrid Search and RRF

- **Status:** Accepted
- **Context:** Developer docs queries mix conceptual questions (semantic) and exact parameter/error names (lexical).
- **Decision:** Run Qdrant in Docker using both `BAAI/bge-small-en-v1.5` dense vectors and `Qdrant/bm25` sparse vectors combined with Reciprocal Rank Fusion (RRF), then rerank top ~20 candidates to 5.
- **Consequences:** Strong recall across direct, casual, and exact-symbol questions; requires Docker and re-indexing if embedding dimensions change.
