# Deployment Guide (Stage 5)

- Check host RAM limits **before** deploying: FastEmbed dense + BM25 + cross-encoder reranker can OOM on small free tiers.
- Set `QDRANT_HOST` to the container/service name (never `localhost`) inside Docker Compose.
- Inject `GEMINI_API_KEY` and `GROQ_API_KEY` via platform secrets.
- Display the unofficial FastAPI disclaimer prominently and credit FastAPI's docs.
