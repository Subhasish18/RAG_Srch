# Local Setup Guide

## Prerequisites
- Python 3.11+
- Docker Desktop (with Docker Compose)
- Git
- Free-tier API key for Gemini (and optional Groq backup)

## Steps
1. Create and activate a virtual environment: `python -m venv .venv`
2. Install dependencies: `pip install -e ".[all]"`
3. Copy `.env.example` to `.env` and populate `GEMINI_API_KEY`, `GEMINI_MODEL`, and optional Groq values.
4. Confirm `.env` is ignored by Git (`git status` must never show `.env`).
5. Start Qdrant (or full stack): `docker compose up -d qdrant`
6. Download FastAPI English docs: `python scripts/fetch_fastapi_docs.py`
7. Initialize SQLite schema: `python scripts/init_db.py`
8. Run ingestion: `python scripts/run_ingest.py`
9. Launch API & UI: `make api` and `make ui` (or `make up` for Docker Compose).
