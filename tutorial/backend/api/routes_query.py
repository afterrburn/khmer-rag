"""Query endpoint — runs hybrid search then generates an answer with an LLM."""

import logging

from fastapi import APIRouter
from retrieval.generate import generate_answer
from retrieval.search import hybrid_search

from api.schemas import QueryRequest, QueryResponse, SourceChunk

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/api/query", response_model=QueryResponse)
def query_rag(request: QueryRequest):
    """Query the RAG system.

    Pipeline steps:
    1. Hybrid search (dense + sparse) for relevant chunks
    2. Build context from retrieved chunks
    3. Generate answer using the LLM
    """
    try:
        # Step 1: Retrieve relevant chunks
        results = hybrid_search(request.query)

        # No results — answer directly without context
        if not results:
            return QueryResponse(
                answer="I couldn't find any relevant documents for your question. Try uploading documents first, or rephrase your question.",
                sources=[],
                query=request.query,
            )

        # Step 2: Build context string from retrieved chunks
        context_parts = []
        for i, r in enumerate(results, 1):
            context_parts.append(f"[{i}] {r['text']}")
        context = "\n\n".join(context_parts)

        # Step 3: Generate answer
        answer = generate_answer(context, request.query)

        # Build response with source chunks
        sources = [
            SourceChunk(
                id=r["id"],
                text=r["text"],
                score=r["score"],
                search_type=r["search_type"],
                metadata=r.get("metadata", {}),
            )
            for r in results
        ]

        return QueryResponse(
            answer=answer,
            sources=sources,
            query=request.query,
        )
    except Exception as e:
        logger.exception("Query failed: %s", e)
        error_str = str(e)
        if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str or "rate" in error_str.lower():
            msg = "The LLM API rate limit was reached. Please wait a moment and try again."
        elif "401" in error_str or "403" in error_str or "API key" in error_str.lower():
            msg = "There's an issue with the LLM API key configuration. Check your .env file."
        else:
            msg = "Sorry, something went wrong while processing your question. Please try again."
        return QueryResponse(
            answer=msg,
            sources=[],
            query=request.query,
        )
