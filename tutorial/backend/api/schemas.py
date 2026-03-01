"""Pydantic request/response models for the tutorial API."""

from datetime import datetime

from pydantic import BaseModel


class UploadResponse(BaseModel):
    filename: str
    chunks_created: int
    message: str


class QueryRequest(BaseModel):
    query: str


class SourceChunk(BaseModel):
    id: int
    text: str
    score: float
    search_type: str
    metadata: dict = {}


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]
    query: str


class HealthResponse(BaseModel):
    status: str
    message: str


class DocumentInfo(BaseModel):
    id: int
    filename: str
    chunks_count: int
    enabled: bool
    created_at: datetime


class ChunkInfo(BaseModel):
    id: int
    text: str
    metadata: dict = {}
    created_at: datetime


class DocumentToggleRequest(BaseModel):
    enabled: bool
