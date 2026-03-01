"""Hybrid search query engine for Khmer RAG."""

from llama_index.core import VectorStoreIndex
from llama_index.core.base.base_query_engine import BaseQueryEngine
from llama_index.core.llms import LLM
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.postgres import PGVectorStore

from app.core.config import settings
from app.khmer.preprocessor import preprocess_khmer
from app.retrieval.prompts import KHMER_QA_PROMPT, KHMER_REFINE_PROMPT


def build_query_engine(
    vector_store: PGVectorStore,
    embed_model: HuggingFaceEmbedding,
    llm: LLM,
) -> BaseQueryEngine:
    """Build a hybrid search query engine.

    Combines dense cosine similarity (BGE-M3 vectors) with sparse keyword
    search (PostgreSQL tsvector) for robust Khmer retrieval.
    """
    index = VectorStoreIndex.from_vector_store(
        vector_store=vector_store,
        embed_model=embed_model,
    )
    return index.as_query_engine(
        llm=llm,
        similarity_top_k=settings.SIMILARITY_TOP_K,
        vector_store_query_mode="hybrid",
        sparse_top_k=settings.SPARSE_TOP_K,
        text_qa_template=KHMER_QA_PROMPT,
        refine_template=KHMER_REFINE_PROMPT,
    )


def query_with_preprocessing(
    query_engine: BaseQueryEngine,
    query_text: str,
) -> dict:
    """Query with Khmer preprocessing applied to the input.

    Returns the answer text and source nodes for evaluation.
    """
    preprocessed_query = preprocess_khmer(query_text)
    response = query_engine.query(preprocessed_query)

    source_nodes = [
        {
            "text": node.text,
            "score": node.score,
            "metadata": node.metadata,
        }
        for node in response.source_nodes
    ]

    return {
        "answer": str(response),
        "source_nodes": source_nodes,
        "original_query": query_text,
        "preprocessed_query": preprocessed_query,
    }
