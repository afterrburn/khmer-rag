"""Embedding with BGE-M3 via sentence-transformers directly.

Educational note: Instead of using LlamaIndex's embedding wrapper, we call
sentence-transformers directly. This shows what happens under the hood:
the model encodes text into a 1024-dim dense vector for cosine similarity.
"""

from config import settings
from sentence_transformers import SentenceTransformer

# Lazy-loaded singleton — the model is large so we only load it once
_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.EMBEDDING_MODEL)
    return _model


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a batch of texts, returning a list of 1024-dim vectors."""
    model = _get_model()
    embeddings = model.encode(texts, normalize_embeddings=True)
    return embeddings.tolist()


def embed_query(text: str) -> list[float]:
    """Embed a single query string."""
    return embed_texts([text])[0]
