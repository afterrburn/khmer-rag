"""Ingest API endpoints."""

from fastapi import APIRouter, UploadFile

from app.api.schemas import IngestDirectoryRequest, IngestResponse, IngestTextRequest
from app.core.database import get_vector_store
from app.ingestion.loaders import load_directory, load_text
from app.ingestion.pipeline import ingest_documents

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/text", response_model=IngestResponse)
async def ingest_text(request: IngestTextRequest) -> IngestResponse:
    """Ingest raw text content."""
    documents = load_text(request.text, request.metadata)
    vector_store = get_vector_store()
    count = await ingest_documents(documents, vector_store)
    return IngestResponse(nodes_created=count, message=f"Ingested {count} nodes from text")


@router.post("/directory", response_model=IngestResponse)
async def ingest_directory(request: IngestDirectoryRequest) -> IngestResponse:
    """Ingest all documents from a directory."""
    documents = load_directory(request.path, request.recursive)
    vector_store = get_vector_store()
    count = await ingest_documents(documents, vector_store)
    return IngestResponse(
        nodes_created=count,
        message=f"Ingested {count} nodes from {request.path}",
    )


@router.post("/upload", response_model=IngestResponse)
async def ingest_upload(file: UploadFile) -> IngestResponse:
    """Ingest an uploaded file."""
    content = await file.read()
    text = content.decode("utf-8")
    documents = load_text(text, metadata={"filename": file.filename})
    vector_store = get_vector_store()
    count = await ingest_documents(documents, vector_store)
    return IngestResponse(
        nodes_created=count,
        message=f"Ingested {count} nodes from {file.filename}",
    )
