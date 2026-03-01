"""Tutorial Khmer RAG — FastAPI application.

A from-scratch RAG system (no LlamaIndex) for educational purposes.
Run with: uvicorn main:app --reload --port 8001
"""

from contextlib import asynccontextmanager

from api.routes_documents import router as documents_router
from api.routes_ingest import router as ingest_router
from api.routes_query import router as query_router
from api.schemas import HealthResponse
from db import init_db
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    init_db()
    yield


app = FastAPI(
    title="Tutorial Khmer RAG",
    description="Educational RAG system built from scratch — no LlamaIndex",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS for frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents_router)
app.include_router(ingest_router)
app.include_router(query_router)


@app.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(status="ok", message="Tutorial RAG backend is running")
