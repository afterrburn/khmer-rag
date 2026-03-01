"""Pydantic request/response models for the API."""

from pydantic import BaseModel


class IngestTextRequest(BaseModel):
    text: str
    metadata: dict | None = None


class IngestDirectoryRequest(BaseModel):
    path: str
    recursive: bool = True


class IngestResponse(BaseModel):
    nodes_created: int
    message: str


class QueryRequest(BaseModel):
    query: str


class SourceNode(BaseModel):
    text: str
    score: float | None = None
    metadata: dict = {}


class QueryResponse(BaseModel):
    answer: str
    source_nodes: list[SourceNode]
    original_query: str
    preprocessed_query: str
