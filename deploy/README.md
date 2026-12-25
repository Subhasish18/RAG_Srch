# Deployment Notes (Stage 5)

This directory holds host-specific deployment manifests and sizing checklists for Stage 5.

## Important Constraints from the Project Plan
- **Memory budget:** Embedding (`BAAI/bge-small-en-v1.5`), BM25 (`Qdrant/bm25`), and cross-encoder reranker all run locally via FastEmbed. Verify host RAM before deploying (free-tier instances with 512 MB RAM will OOM).
- **Secrets:** Set `GEMINI_API_KEY` and `GROQ_API_KEY` via the host's secret manager; never bake `.env` into Docker images.
- **Public data only:** Gemini's free tier may use prompts to improve Google products.
- **Unofficial disclaimer:** Label the deployed demo clearly as unofficial and credit FastAPI's documentation.
