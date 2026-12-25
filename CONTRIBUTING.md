# Contributing to DocsBot

Thank you for helping improve DocsBot!

## Ground Rules
1. Respect **v1 scope**: no logins, voice, multi-language support, real GitHub posting, second documentation source, or fine-tuning until Stages 1–5 are complete.
2. **Never add a third agent tool** in v1 (`search_docs` and `draft_issue` only).
3. Put **model calls only inside `src/docsbot/llm/`** and keep model names configurable via settings/`.env`.
4. Never commit `.env`, raw docs (`data/raw/`), local SQLite DBs, or API keys.

## Local Workflow
```bash
python -m venv .venv
# Activate .venv, then:
pip install -e ".[all]"
pre-commit install
```

Before opening a pull request:
- Run `make lint`, `make format`, `make typecheck`, and `make test-unit`.
- Run `make test-security` if you touched prompts, citations, agent loop, or draft confirmation.
- Run `make eval-retrieval` (zero LLM calls) if you changed chunking, embeddings, BM25, RRF, or reranking.
- Update relevant ADRs under `docs/adr/` if you change an architectural decision.
