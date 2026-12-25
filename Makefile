.PHONY: help install up down logs fetch-docs ingest reset-index init-db api ui lint format typecheck test test-unit test-security eval-retrieval eval-e2e smoke clean

PYTHON ?= python
PYTEST ?= pytest

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-18s %s\n", $$1, $$2}'

install: ## Install package with all optional extras (ui, eval, dev)
	$(PYTHON) -m pip install -e ".[all]"

up: ## Start Qdrant, API, and Streamlit UI with Docker Compose
	docker compose up --build -d

down: ## Stop Docker Compose stack
	docker compose down

logs: ## Follow Docker Compose logs
	docker compose logs -f

fetch-docs: ## Download FastAPI English Markdown docs and record commit + license
	$(PYTHON) scripts/fetch_fastapi_docs.py

init-db: ## Initialize SQLite schema for local issue drafts
	$(PYTHON) scripts/init_db.py

ingest: ## Parse, chunk, embed, and index FastAPI docs into Qdrant
	$(PYTHON) scripts/run_ingest.py

reset-index: ## Delete and recreate the Qdrant collection before re-indexing
	$(PYTHON) scripts/reset_qdrant_collection.py

api: ## Run FastAPI backend locally with reload
	uvicorn docsbot.api.main:app --host 0.0.0.0 --port 8000 --reload

ui: ## Run Streamlit chat frontend locally
	streamlit run ui/chat.py --server.port 8501

lint: ## Run Ruff linter
	ruff check src tests eval scripts ui

format: ## Format codebase with Ruff
	ruff format src tests eval scripts ui

typecheck: ## Run strict mypy type checks on src/docsbot
	mypy

test: ## Run all tests
	$(PYTEST)

test-unit: ## Run fast unit tests (no Docker, network, or LLM keys)
	$(PYTEST) -m unit

test-security: ## Run safety & security tests (injection, citations, confirmation)
	$(PYTEST) -m security

eval-retrieval: ## Run Recall@5 and MRR retrieval-only evaluation (zero LLM calls)
	$(PYTHON) eval/runners/run_retrieval_eval.py

eval-e2e: ## Run full evaluation harness (uses LLM quota — check free-tier limits!)
	$(PYTHON) eval/run_eval.py

smoke: ## Run basic end-to-end smoke check against local API
	$(PYTHON) scripts/smoke_test.py

clean: ## Remove Python caches and temporary test artifacts
	rm -rf .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage dist build
