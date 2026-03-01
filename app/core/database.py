"""pgvector store setup for LlamaIndex."""

from llama_index.vector_stores.postgres import PGVectorStore

from app.core.config import settings


def get_vector_store() -> PGVectorStore:
    """Create a PGVectorStore with hybrid search (dense cosine + tsvector keyword).

    Hybrid search is critical for Khmer: word segmentation is imperfect, so
    keyword fallback (tsvector) catches what semantic search misses.
    """
    return PGVectorStore.from_params(
        database=settings.PG_DATABASE,
        host=settings.PG_HOST,
        port=settings.PG_PORT,
        user=settings.PG_USER,
        password=settings.PG_PASSWORD,
        table_name="khmer_documents",
        embed_dim=settings.EMBEDDING_DIM,
        hybrid_search=True,
        text_search_config="simple",  # "simple" works for non-Latin scripts
        hnsw_kwargs={
            "hnsw_m": 16,
            "hnsw_ef_construction": 64,
            "hnsw_ef_search": 40,
            "hnsw_dist_method": "vector_cosine_ops",
        },
    )
