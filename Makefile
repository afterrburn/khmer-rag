.PHONY: help setup db db-stop db-logs install dev test test-e2e lint format server ingest fetch-samples eval clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ── Setup ──────────────────────────────────────────────

setup: install db ## Full setup: install deps + start database
	cp -n .env.example .env 2>/dev/null || true
	@echo "\n✓ Setup complete. Edit .env with your API keys, then run: make fetch-samples"

install: ## Install project dependencies
	uv sync --extra dev

db: ## Start PostgreSQL + pgvector (docker)
	@docker start khmer-rag-pg 2>/dev/null || \
		docker run -d \
			--name khmer-rag-pg \
			-e POSTGRES_DB=khmer_rag \
			-e POSTGRES_USER=postgres \
			-e POSTGRES_PASSWORD=postgres \
			-p 5433:5432 \
			pgvector/pgvector:pg16
	@echo "Waiting for PostgreSQL..."
	@until docker exec khmer-rag-pg pg_isready -U postgres > /dev/null 2>&1; do sleep 1; done
	@echo "✓ PostgreSQL ready on port 5433"

db-stop: ## Stop PostgreSQL
	docker stop khmer-rag-pg

db-logs: ## Show PostgreSQL logs
	docker logs -f khmer-rag-pg

# ── Development ────────────────────────────────────────

server: ## Start FastAPI dev server with reload
	uv run uvicorn app.main:app --reload --port 8000

test: ## Run tests
	uv run pytest tests/ -v

lint: ## Run linter
	uv run ruff check .

format: ## Format code
	uv run ruff format .
	uv run ruff check --fix .

# ── RAG Pipeline ───────────────────────────────────────

fetch-samples: ## Fetch sample Khmer Wikipedia articles
	uv run fetch-samples

ingest: ## Ingest documents from data/documents/
	uv run ingest data/documents/

eval: ## Run RAGAS evaluation on baseline dataset
	uv run evaluate data/eval_sets/baseline.json

test-e2e: ## Full E2E: ingest docs + query with Gemini + verify answers
	uv run python scripts/test_e2e.py

# ── Cleanup ────────────────────────────────────────────

clean: ## Remove docker container and .venv
	docker rm -f khmer-rag-pg 2>/dev/null || true
	rm -rf .venv .pytest_cache .ruff_cache __pycache__
