.PHONY: help setup install-backend install-frontend db backend frontend dev stop up restart test-e2e clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ── Setup ──────────────────────────────────────────────

setup: install-backend install-frontend ## Full setup: install all deps
	@echo "\n✓ Setup complete. Run 'make dev' to start everything."

install-backend: ## Install backend Python deps
	cd backend && uv pip install -r requirements.txt 2>/dev/null || cd backend && pip install -r requirements.txt

install-frontend: ## Install frontend Node deps
	cd frontend && npm install

# ── Database ───────────────────────────────────────────

db: ## Start PostgreSQL + pgvector (port 5433)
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

# ── Development ────────────────────────────────────────

backend: ## Start backend only (port 8001)
	cd backend && PYTHONPATH=. uv run uvicorn main:app --reload --port 8001

frontend: ## Start frontend only (port 5173)
	cd frontend && npm run dev

dev: ## Start both backend + frontend (one command)
	@echo "Starting backend on :8001 and frontend on :5173..."
	@cd backend && PYTHONPATH=. uv run uvicorn main:app --reload --port 8001 &
	@sleep 2
	@cd frontend && npm run dev

up: db dev ## Start everything: database + backend + frontend

restart: stop dev ## Restart backend + frontend

stop: ## Stop backend + frontend
	@lsof -ti:8001 | xargs kill -9 2>/dev/null && echo "✓ Backend stopped" || echo "Backend not running"
	@lsof -ti:5173 | xargs kill -9 2>/dev/null && echo "✓ Frontend stopped" || echo "Frontend not running"

# ── Testing ────────────────────────────────────────────

test-e2e: ## Run Playwright E2E tests (requires backend + frontend)
	cd tests/e2e && npx playwright test

# ── Cleanup ────────────────────────────────────────────

clean: ## Clean generated files
	rm -rf frontend/node_modules frontend/dist
