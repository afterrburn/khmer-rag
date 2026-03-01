"""Hybrid search — combines dense (vector) and sparse (keyword) retrieval.

Educational note: Hybrid search merges results from two different retrieval
strategies. Dense search finds semantically similar chunks (good for
paraphrases). Sparse search finds keyword-matching chunks (good for exact
terms). Combining them handles more query types than either alone.
"""

from config import settings
from khmer import is_khmer_text, normalize_khmer, segment_khmer
from pipeline.embedder import embed_query
from pipeline.store import search_dense, search_sparse


def hybrid_search(query: str) -> list[dict]:
    """Run hybrid search: preprocess query, then merge dense + sparse results."""
    # Step 1: Preprocess query with Khmer NLP
    processed_query = normalize_khmer(query)
    if is_khmer_text(processed_query):
        processed_query = segment_khmer(processed_query)

    # Step 2: Dense search (semantic similarity)
    query_embedding = embed_query(processed_query)
    dense_results = search_dense(query_embedding, top_k=settings.SIMILARITY_TOP_K)

    # Step 3: Sparse search (keyword matching)
    sparse_results = search_sparse(processed_query, top_k=settings.SPARSE_TOP_K)

    # Step 4: Merge results, deduplicating by chunk id
    seen_ids = set()
    merged = []

    for result in dense_results:
        seen_ids.add(result["id"])
        result["search_type"] = "dense"
        merged.append(result)

    for result in sparse_results:
        if result["id"] not in seen_ids:
            result["search_type"] = "sparse"
            merged.append(result)

    return merged
