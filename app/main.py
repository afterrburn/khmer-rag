"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router_ingest import router as ingest_router
from app.api.router_query import router as query_router
from app.core.config import settings
from app.core.observability import setup_observability

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_observability()
    yield


app = FastAPI(
    title="Khmer RAG",
    description="Khmer language Retrieval-Augmented Generation system",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(ingest_router, prefix=settings.API_V1_PREFIX)
app.include_router(query_router, prefix=settings.API_V1_PREFIX)


@app.get("/health")
async def health():
    return {"status": "ok"}
