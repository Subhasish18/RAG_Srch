# ADR 0002: Run Embeddings, BM25, and Reranker Locally via FastEmbed

- **Status:** Accepted
- **Context:** Project must run free on an 8 GB RAM laptop without hitting API quotas during retrieval evaluations.
- **Decision:** Use FastEmbed locally for dense embeddings, BM25 sparse vectors, and a small cross-encoder reranker; load models once per process.
- **Consequences:** Zero LLM/API cost for Recall@5 and MRR sweeps; deployment hosts must have sufficient RAM to avoid OOM crashes.
