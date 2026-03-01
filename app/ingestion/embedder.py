"""BGE-M3 embedding model wrapper for Khmer text."""

from llama_index.embeddings.huggingface import HuggingFaceEmbedding

from app.core.config import settings


def get_embed_model() -> HuggingFaceEmbedding:
    """Get the BGE-M3 embedding model.

    BGE-M3 is chosen because:
    - Explicitly tested and validated on Khmer language
    - 1024-dim dense vectors with 8192 token context
    - Open-source, runs locally (no API cost, data stays on machine)
    - Supports dense + sparse + colbert retrieval modes
    """
    return HuggingFaceEmbedding(
        model_name=settings.EMBEDDING_MODEL,
        embed_batch_size=32,
    )
