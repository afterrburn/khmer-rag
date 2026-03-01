"""LlamaIndex IngestionPipeline for Khmer document processing.

Pipeline: KhmerPreprocess → SentenceSplit → BGE-M3 Embed → PGVectorStore
"""

from llama_index.core import Document
from llama_index.core.ingestion import IngestionPipeline
from llama_index.core.node_parser import SentenceSplitter
from llama_index.vector_stores.postgres import PGVectorStore

from app.core.config import settings
from app.ingestion.embedder import get_embed_model
from app.khmer.preprocessor import KhmerPreprocessTransform


def build_ingestion_pipeline(vector_store: PGVectorStore) -> IngestionPipeline:
    """Build the ingestion pipeline with Khmer-aware preprocessing.

    The KhmerPreprocessTransform runs before chunking so that word boundaries
    are established before the SentenceSplitter tries to find split points.
    """
    return IngestionPipeline(
        transformations=[
            KhmerPreprocessTransform(),
            SentenceSplitter(
                chunk_size=settings.CHUNK_SIZE,
                chunk_overlap=settings.CHUNK_OVERLAP,
                paragraph_separator="\n\n",
            ),
            get_embed_model(),
        ],
        vector_store=vector_store,
    )


async def ingest_documents(
    documents: list[Document],
    vector_store: PGVectorStore,
) -> int:
    """Ingest documents through the pipeline. Returns number of nodes created."""
    pipeline = build_ingestion_pipeline(vector_store)
    nodes = pipeline.run(documents=documents, show_progress=True)
    return len(nodes)
