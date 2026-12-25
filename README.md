# DocsBot — Unofficial FastAPI Docs RAG Support Agent

> **Unofficial project:** DocsBot is an independent developer docs assistant built over public [FastAPI](https://fastapi.tiangolo.com/) documentation. It is **not** an official FastAPI tool. Credit goes to the FastAPI authors and documentation contributors.

DocsBot answers developer questions about FastAPI using **hybrid search (dense + BM25)**, **Reciprocal Rank Fusion (RRF)**, **cross-encoder reranking**, and **verified inline citations**. When the docs do not solve a problem, the agent can draft a structured GitHub issue **saved locally in SQLite** (only after explicit user confirmation — never posted to GitHub).

---

## Status & Version 1 Scope

- **In scope (v1):**
  - FastAPI English Markdown docs (with resolved external code examples)
  - Two agent tools only: `search_docs` and `draft_issue`
  - Manual tool-calling loop capped at 4 steps
  - Code-enforced user confirmation before saving any issue draft
  - Weak-retrieval refusal ("I couldn't find this") and allowlist citation verification
  - Free-tier friendly stack on an 8 GB RAM laptop (local FastEmbed + Qdrant in Docker + SQLite)
  - 50–100 question evaluation harness (60 planned dev/test mix + 15 locked holdout questions)
- **Out of scope (v1):**
  - User logins, voice input, multiple languages, posting to real GitHub repositories, a second project's docs, model fine-tuning.

> **Free-tier privacy note:** Gemini's free tier uses content to improve Google's products. Send **only public FastAPI documentation** — never private code, credentials, or API keys.

---

## Tech Stack

| Layer | Choice | Notes |
| --- | --- | --- |
| Language & API | Python 3.11+, FastAPI | Industry-standard AI backend |
| Markdown parsing | `markdown-it-py` | Preserves headings & fenced code blocks |
| Dense embeddings | `BAAI/bge-small-en-v1.5` (FastEmbed) | Local, free |
| Sparse keyword search | `Qdrant/bm25` (FastEmbed) | Exact parameter & error matching |
| Vector database | Qdrant (Docker) | Native hybrid queries + RRF |
| Reranker | Local cross-encoder (FastEmbed) | Top ~20 candidates → keep top 5 |
| LLM | Gemini Flash-Lite (primary), Groq (backup) | Model names kept in `.env` / settings |
| UI | Streamlit | Chat screen + confirmation widget |
| Issue drafts | SQLite | Local persistence, no DB server needed |
| Testing & packaging | pytest, Ruff, mypy, Docker Compose | One-command startup |

---

## Project Structure

```text
RAG_Srch/
├── src/docsbot/              # Core Python package (PEP 621 src-layout)
│   ├── core/                 # Config (env/settings), constants, exceptions, logging, types
│   ├── schemas/              # Shared Pydantic domain DTOs (documents, chunks, citations, drafts)
│   ├── prompts/              # Versioned Markdown prompt templates + loader
│   ├── ingestion/            # Stage 1: load docs, resolve includes, parse, chunk, IDs, embed, index
│   ├── retrieval/            # Stage 2: Qdrant store, dense, BM25, RRF fusion, reranker, retriever
│   ├── llm/                  # ONLY layer calling Gemini/Groq (router, retry/429, local cache)
│   ├── tools/                # Stage 3: strictly `search_docs` and `draft_issue`
│   ├── agent/                # Stage 3: manual loop (max 4 steps), parser, stopping policies
│   ├── citations/            # Stage 4: extract, verify against retrieved IDs, format links
│   ├── safety/               # Stage 4: confirmation gate, refusal detector, injection guard, redaction
│   ├── storage/              # SQLite manager, migrations, repositories (drafts, cache, feedback)
│   ├── observability/        # Stage latency timers, request tracing, in-process counters
│   └── api/                  # FastAPI factory, DI, middleware, error handlers, v1 routes/schemas
├── ui/                       # Stage 5: Streamlit chat app (`chat.py`), components & multipage views
├── eval/                     # Stage 2+: questions, configs, metrics, runners, rubric & results
├── tests/                    # Multi-tier suite: unit/, integration/, e2e/, security/, fixtures/
├── scripts/                  # Fetch docs, init DB, ingest, reset Qdrant, smoke test, quota check
├── data/                     # Gitignored raw docs, metadata manifest, processed, cache, sqlite, feedback
├── docker/                   # api/ui/ingest Dockerfiles and Qdrant config overrides
├── deploy/                   # Deployment sizing & host checklists (mind RAM limits)
├── docs/                     # Architecture, ADRs, setup/eval guides, runbooks, demo script, notes
├── requirements/             # Modular requirement files (base, ui, eval, dev)
├── .github/                  # CI, retrieval eval workflow, Docker build, gitleaks scan, templates
├── docker-compose.yml        # Full local stack (Qdrant + API + Streamlit UI)
├── docker-compose.dev.yml    # Hot-reload dev overrides
├── pyproject.toml            # Canonical PEP 621 config (hatchling, ruff, mypy, pytest)
├── requirements.txt          # Convenience pointer matching original project plan
├── Makefile                  # Common developer commands
└── .env.example              # Variable names only — NEVER commit real keys
```

---

## Build Roadmap (Matches Project Plan)

- [ ] **Stage 1 — Basic RAG:** fetch FastAPI docs (record commit & license), resolve code includes, heading-aware chunking (300–500 tokens, intact code fences), Qdrant indexing, cited answer via `/ask`.
- [ ] **Stage 2 — Better retrieval:** write 60-question test set (15 holdout), record dense-only baseline, add BM25 + RRF + reranking (20 → 5), compare all 4 setups in one table.
- [ ] **Stage 3 — Agent:** typed `search_docs` & `draft_issue` tools, manual loop capped at 4 steps, SQLite draft storage.
- [ ] **Stage 4 — Safety & checks:** code-enforced draft confirmation, weak-retrieval refusal, strict citation allowlist verification, treat doc text as data.
- [ ] **Stage 5 — Ship:** Streamlit UI + Docker Compose, deploy (check RAM limit), README with diagram & measured results, 2-min demo video, user testing with 5 developers.

---

## Evaluation Targets (Starting Goals)

| Metric | Question Answered | Target |
| --- | --- | --- |
| Recall@5 | Is the right passage in the top 5? | ≥ 85% |
| MRR | How high does it rank? | Higher than baseline |
| Answer correctness | Is the answer right? (manual check) | ≥ 80% |
| Citation accuracy | Does the cited section support it? | ≥ 90% |
| Refusal accuracy | Does it decline when it should? | 5 of 6 |
| Tool choice | Did it pick the right action? | ≥ 90% |
| Latency | Seconds per answer | < 8 s |

*(Populate this section with **only measured numbers** once Stage 2–5 runs complete.)*

---

## Quick Start (Once Implemented)

```bash
cp .env.example .env       # Fill in GEMINI_API_KEY (and optional GROQ_API_KEY) + model names
make install               # Or: pip install -e ".[all]"
make fetch-docs            # Download FastAPI English docs + record commit SHA & license
make up                    # Start Qdrant, FastAPI backend (:8000), and Streamlit UI (:8501)
make init-db               # Initialize SQLite schema for local issue drafts
make ingest                # Chunk, embed, and upsert docs into Qdrant
make test-unit             # Fast isolated unit tests
make eval-retrieval        # Recall@5 and MRR (zero LLM calls)
```

---

## Documentation

- Project plan: [`RAG support agent project plan.md`](RAG%20support%20agent%20project%20plan.md)
- Architecture: [`docs/architecture/system_overview.md`](docs/architecture/system_overview.md)
- Decisions (ADRs): [`docs/adr/README.md`](docs/adr/README.md)
- Setup & Guides: [`docs/guides/local_setup.md`](docs/guides/local_setup.md)
- Troubleshooting & Runbooks: [`docs/runbooks/troubleshooting.md`](docs/runbooks/troubleshooting.md)
- Security & Free-Tier Policy: [`SECURITY.md`](SECURITY.md)
