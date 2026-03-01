"""Query API endpoints."""

from fastapi import APIRouter

from app.api.schemas import QueryRequest, QueryResponse
from app.core.database import get_vector_store
from app.core.llm import get_llm
from app.ingestion.embedder import get_embed_model
from app.retrieval.query_engine import build_query_engine, query_with_preprocessing

router = APIRouter(prefix="/query", tags=["query"])

# Module-level cache for expensive resources
_query_engine = None


def _get_query_engine():
    global _query_engine
    if _query_engine is None:
        vector_store = get_vector_store()
        embed_model = get_embed_model()
        llm = get_llm()
        _query_engine = build_query_engine(vector_store, embed_model, llm)
    return _query_engine


@router.post("", response_model=QueryResponse)
async def query(request: QueryRequest) -> QueryResponse:
    """Query the Khmer RAG system."""
    engine = _get_query_engine()
    result = query_with_preprocessing(engine, request.query)
    return QueryResponse(**result)
