"""End-to-end test: ingest documents → query with Gemini → verify answers.

Usage: uv run python scripts/test_e2e.py
"""

import json
import logging
import time
from pathlib import Path

from app.core.config import settings
from app.core.database import get_vector_store
from app.core.llm import get_llm
from app.core.observability import setup_observability
from app.ingestion.embedder import get_embed_model
from app.ingestion.loaders import load_directory
from app.ingestion.pipeline import build_ingestion_pipeline
from app.retrieval.query_engine import build_query_engine, query_with_preprocessing

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def main():
    setup_observability()

    # ── Step 1: Ingest documents ──────────────────────────
    logger.info("=== Step 1: Ingesting documents ===")
    docs_path = Path("data/documents")
    documents = load_directory(docs_path)
    logger.info("Loaded %d documents", len(documents))

    vector_store = get_vector_store()
    pipeline = build_ingestion_pipeline(vector_store)
    nodes = pipeline.run(documents=documents, show_progress=True)
    logger.info("Ingested %d nodes into pgvector", len(nodes))

    # ── Step 2: Build query engine ────────────────────────
    logger.info("=== Step 2: Building query engine (provider=%s, model=%s) ===",
                settings.LLM_PROVIDER, settings.LLM_MODEL)
    embed_model = get_embed_model()
    llm = get_llm()
    query_engine = build_query_engine(vector_store, embed_model, llm)

    # ── Step 3: Run queries from specific_qa.json ─────────
    logger.info("=== Step 3: Querying with specific Q&A pairs ===")
    eval_path = Path("data/eval_sets/specific_qa.json")
    with open(eval_path) as f:
        qa_pairs = json.load(f)

    results = []
    passed = 0

    for i, qa in enumerate(qa_pairs, 1):
        question = qa["question"]
        expected = qa["ground_truth"]
        source = qa.get("source_doc", "")

        logger.info("\n--- Q%d [%s] ---", i, source)
        logger.info("Question: %s", question)

        try:
            result = query_with_preprocessing(query_engine, question)
        except Exception as e:
            logger.warning("Query failed: %s — retrying after 15s", e.__class__.__name__)
            time.sleep(15)
            result = query_with_preprocessing(query_engine, question)

        answer = result["answer"]
        sources_found = [n["metadata"].get("file_name", "") for n in result["source_nodes"]]

        # Check if expected answer content appears in the response
        contains_answer = expected in answer
        results.append({
            "question": question,
            "expected": expected,
            "answer": answer,
            "contains_expected": contains_answer,
            "source_doc": source,
            "retrieved_sources": sources_found,
        })

        status = "PASS" if contains_answer else "CHECK"
        if contains_answer:
            passed += 1
        logger.info("Expected: %s", expected)
        logger.info("Answer:   %s", answer[:200])
        logger.info("Status:   %s", status)

        # Rate limit: free tier is 5 req/min for Gemini
        if settings.LLM_PROVIDER == "gemini":
            time.sleep(13)

    # ── Step 4: Summary ───────────────────────────────────
    print("\n" + "=" * 60)
    print(f"=== E2E TEST RESULTS ({settings.LLM_PROVIDER}/{settings.LLM_MODEL}) ===")
    print("=" * 60)
    for r in results:
        status = "PASS" if r["contains_expected"] else "CHECK"
        print(f"  [{status}] {r['source_doc']}: {r['question'][:50]}...")
    print(f"\nExact match: {passed}/{len(results)}")
    print("(CHECK = answer may be correct but phrased differently)")

    # Save results
    output_path = Path("data/eval_sets/e2e_results.json")
    with open(output_path, "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    logger.info("Results saved to %s", output_path)


if __name__ == "__main__":
    main()
