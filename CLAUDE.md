# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Khmer RAG — a Retrieval-Augmented Generation system for Khmer language. Built with LlamaIndex, FastAPI, and PostgreSQL/pgvector. Uses hybrid search (dense cosine similarity via BGE-M3 + sparse keyword via tsvector) to handle Khmer's imperfect word segmentation.

## Common Commands

```bash
make setup          # Full setup: install deps + start database
make install        # Install deps (uv sync --extra dev)
make db             # Start PostgreSQL+pgvector container (port 5433)
make server         # FastAPI dev server with reload (port 8000)
make test           # Run all tests (uv run pytest tests/ -v)
make lint           # Ruff linter
make format         # Ruff format + autofix

# Single test
uv run pytest tests/test_chunker.py -v
uv run pytest tests/test_chunker.py::test_name -v

# RAG pipeline
make fetch-samples  # Fetch sample Khmer Wikipedia articles
make ingest         # Ingest documents from data/documents/
make eval           # Run RAGAS evaluation
make test-e2e       # Full E2E: ingest + query + verify
```

## Architecture

### App Layers (`app/`)

- **`api/`** — FastAPI routers (`router_ingest.py`, `router_query.py`) and request/response schemas. Routes are prefixed with `/api/v1`.
- **`core/`** — Config (`Settings` via pydantic-settings, reads `.env`), database (pgvector store), LLM provider factory (Gemini/Anthropic/OpenAI), and Langfuse observability setup.
- **`khmer/`** — Khmer NLP preprocessing pipeline: Unicode normalization → language detection → word segmentation (via khmer-nltk). `KhmerPreprocessTransform` is a LlamaIndex `TransformComponent` that plugs into ingestion/query pipelines.
- **`ingestion/`** — Document ingestion pipeline: KhmerPreprocess → SentenceSplitter → BGE-M3 embedding → PGVectorStore. Loaders handle PDF and HTML.
- **`retrieval/`** — Hybrid query engine combining dense + sparse search. Applies Khmer preprocessing to queries. Custom Khmer QA/refine prompts.
- **`evaluation/`** — RAGAS evaluation integration with dataset management.

### Key Data Flow

1. **Ingest**: Documents → Khmer preprocessing → chunking → BGE-M3 embeddings → pgvector
2. **Query**: User query → Khmer preprocessing → hybrid search (cosine + tsvector) → LLM generates answer with retrieved context

### Configuration

All config via environment variables / `.env` file (see `.env.example`). Key settings: `LLM_PROVIDER` (gemini/anthropic/openai), `EMBEDDING_MODEL`, `CHUNK_SIZE`, `CHUNK_OVERLAP`, `SIMILARITY_TOP_K`, `SPARSE_TOP_K`.

## Tech Stack

- **Python 3.13+**, managed with `uv`
- **LlamaIndex** for RAG orchestration
- **FastAPI** for the API layer
- **PostgreSQL 16 + pgvector** for vector storage (runs in Docker on port 5433)
- **BGE-M3** (`BAAI/bge-m3`) for multilingual embeddings
- **khmer-nltk** for Khmer word segmentation
- **Langfuse** for observability
- **RAGAS** for evaluation
- **Ruff** for linting/formatting, **pytest** for tests
