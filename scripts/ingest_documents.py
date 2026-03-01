"""CLI script to bulk-ingest documents from a directory."""

import argparse
import logging

from app.core.database import get_vector_store
from app.core.observability import setup_observability
from app.ingestion.loaders import load_directory
from app.ingestion.pipeline import build_ingestion_pipeline

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Ingest documents into Khmer RAG")
    parser.add_argument("path", help="Directory containing documents to ingest")
    parser.add_argument("--no-recursive", action="store_true", help="Don't recurse into subdirs")
    args = parser.parse_args()

    setup_observability()

    logger.info("Loading documents from %s", args.path)
    documents = load_directory(args.path, recursive=not args.no_recursive)
    logger.info("Loaded %d documents", len(documents))

    if not documents:
        logger.warning("No documents found in %s", args.path)
        return

    vector_store = get_vector_store()
    pipeline = build_ingestion_pipeline(vector_store)
    nodes = pipeline.run(documents=documents, show_progress=True)
    logger.info("Ingested %d nodes into pgvector", len(nodes))


if __name__ == "__main__":
    main()
