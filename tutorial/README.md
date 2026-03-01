# Tutorial: Khmer RAG from Scratch

An educational RAG (Retrieval-Augmented Generation) system for Khmer language, built **without LlamaIndex** to show every step transparently.

## What You'll Learn

This tutorial walks through each component of a RAG pipeline:

1. **Document Loading** — Extract text from PDF and text files
2. **Khmer Preprocessing** — Unicode normalization + word segmentation (Khmer has no spaces between words)
3. **Chunking** — Split documents into overlapping chunks that fit the embedding model's context
4. **Embedding** — Convert text chunks to 1024-dim vectors using BGE-M3
5. **Vector Storage** — Store embeddings in PostgreSQL with pgvector for similarity search
6. **Hybrid Search** — Combine dense (cosine similarity) and sparse (keyword tsvector) retrieval
7. **LLM Generation** — Feed retrieved context to an LLM to generate answers

## Architecture

```
User Query
    │
    ▼
┌─────────────────┐
│ Khmer Preprocess │  ← Unicode normalize + word segment
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌────────┐
│ Dense  │ │ Sparse │  ← BGE-M3 cosine  │  tsvector keyword
│ Search │ │ Search │
└────┬───┘ └───┬────┘
     └────┬────┘
          ▼
   ┌─────────────┐
   │ Merge + Rank │
   └──────┬──────┘
          ▼
   ┌─────────────┐
   │ LLM Generate │  ← Gemini / Anthropic / OpenAI
   └──────┬──────┘
          ▼
      Answer + Sources
```

## Prerequisites

- Python 3.13+
- Node.js 20+
- Docker (for PostgreSQL + pgvector)
- One of: Google AI API key, Anthropic API key, or OpenAI API key

## Quick Start

```bash
# 1. Start the database (from the project root)
make db

# 2. Install dependencies
cd tutorial
make setup

# 3. Start the backend (port 8001)
make backend

# 4. In another terminal, start the frontend (port 5173)
make frontend

# 5. Open http://localhost:5173 in your browser
```

## Project Structure

```
tutorial/
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Settings from .env
│   ├── db.py                # Raw SQL database setup
│   ├── khmer/
│   │   ├── normalizer.py    # Unicode normalization
│   │   └── segmenter.py     # Word segmentation via khmer-nltk
│   ├── pipeline/
│   │   ├── loader.py        # PDF + text file loading
│   │   ├── chunker.py       # Text chunking with overlap
│   │   ├── embedder.py      # BGE-M3 via sentence-transformers
│   │   └── store.py         # pgvector insert + search (raw SQL)
│   ├── retrieval/
│   │   ├── prompts.py       # Plain f-string QA prompt
│   │   ├── search.py        # Hybrid search orchestration
│   │   └── generate.py      # Multi-provider LLM generation
│   ├── api/
│   │   ├── schemas.py       # Pydantic request/response models
│   │   ├── routes_ingest.py # POST /api/upload
│   │   └── routes_query.py  # POST /api/query
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api.ts           # Backend API client
│   │   ├── App.tsx          # Router setup
│   │   ├── pages/           # Upload + Chat pages
│   │   ├── components/      # Reusable UI components
│   │   └── styles/          # Plain CSS
│   └── package.json
├── tests/e2e/               # Playwright E2E tests
├── Makefile
└── README.md
```

## Step-by-Step Walkthrough

### Step 1: Khmer Preprocessing (`backend/khmer/`)

Khmer script doesn't use spaces between words. Before we can search or embed text, we need to:

- **Normalize Unicode** — Apply NFC normalization and remove zero-width characters that sneak into Khmer text
- **Segment words** — Use `khmer-nltk` to insert spaces at word boundaries so the embedding model can tokenize properly

### Step 2: Document Loading (`backend/pipeline/loader.py`)

We support PDF files (via `pymupdf`) and plain text files. Each loader extracts raw text and attaches metadata (filename, page number).

### Step 3: Chunking (`backend/pipeline/chunker.py`)

Documents are split into overlapping chunks (default 512 chars with 50 char overlap). We split on paragraph boundaries first, then sentences, to keep semantic units together.

### Step 4: Embedding (`backend/pipeline/embedder.py`)

Each chunk is encoded into a 1024-dimensional vector using `BAAI/bge-m3`, a multilingual model that handles Khmer well. We use `sentence-transformers` directly — no framework wrapper.

### Step 5: Vector Storage (`backend/pipeline/store.py`, `backend/db.py`)

Chunks and their embeddings go into PostgreSQL with the `pgvector` extension. We use raw SQL so you can see exactly what happens:

- `INSERT` with `vector` type casting
- Cosine similarity search with the `<=>` operator
- HNSW index for fast approximate nearest neighbor search

### Step 6: Hybrid Search (`backend/retrieval/search.py`)

Queries hit two search paths:

- **Dense search**: Embed the query → find nearest vectors by cosine distance
- **Sparse search**: Use PostgreSQL `tsvector` full-text search for keyword matching

Results are merged and deduplicated.

### Step 7: LLM Generation (`backend/retrieval/generate.py`)

The retrieved chunks become the context in a QA prompt. We call the LLM API directly (Gemini, Anthropic, or OpenAI SDK) — you can see exactly how the prompt is constructed and sent.

## Configuration

All settings come from the root `.env` file. Key variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `PG_HOST` | localhost | PostgreSQL host |
| `PG_PORT` | 5433 | PostgreSQL port |
| `LLM_PROVIDER` | gemini | LLM provider (gemini/anthropic/openai) |
| `LLM_MODEL` | gemini-2.5-flash | Model name |
| `EMBEDDING_MODEL` | BAAI/bge-m3 | Embedding model |
| `CHUNK_SIZE` | 512 | Max chunk size in characters |
| `SIMILARITY_TOP_K` | 5 | Dense search results |
| `SPARSE_TOP_K` | 3 | Sparse search results |

## Comparison with Main App

The main `app/` uses LlamaIndex for orchestration. This tutorial implements the same concepts from scratch:

| Concept | Main App (LlamaIndex) | Tutorial (from scratch) |
|---------|----------------------|------------------------|
| Embedding | `LlamaIndex HuggingFaceEmbedding` | `sentence-transformers` directly |
| Vector Store | `LlamaIndex PGVectorStore` | Raw SQL with `psycopg2` |
| Chunking | `SentenceSplitter` | Custom paragraph/sentence splitter |
| Prompts | `PromptTemplate` | Plain f-strings |
| Search | `VectorStoreIndex.as_query_engine()` | Manual dense + sparse merge |
