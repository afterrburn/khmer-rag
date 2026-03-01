"""CLI script to run RAGAS evaluation on an eval dataset."""

import argparse
import json
import logging

from app.core.database import get_vector_store
from app.core.llm import get_llm
from app.core.observability import setup_observability
from app.evaluation.datasets import EvalDataset
from app.evaluation.ragas_eval import run_evaluation
from app.ingestion.embedder import get_embed_model
from app.retrieval.query_engine import build_query_engine, query_with_preprocessing

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Run RAGAS evaluation")
    parser.add_argument("eval_set", help="Path to eval dataset JSON")
    parser.add_argument("--output", "-o", help="Path to save results JSON")
    args = parser.parse_args()

    setup_observability()

    # Load eval dataset
    dataset = EvalDataset.from_json(args.eval_set)
    logger.info("Loaded %d eval items", len(dataset.items))

    # Build query engine
    vector_store = get_vector_store()
    embed_model = get_embed_model()
    llm = get_llm()
    query_engine = build_query_engine(vector_store, embed_model, llm)

    # Run queries and collect results
    questions, answers, contexts, ground_truths = [], [], [], []

    for item in dataset.items:
        logger.info("Querying: %s", item.question[:50])
        result = query_with_preprocessing(query_engine, item.question)

        questions.append(item.question)
        answers.append(result["answer"])
        contexts.append([node["text"] for node in result["source_nodes"]])
        if item.ground_truth:
            ground_truths.append(item.ground_truth)

    # Run RAGAS evaluation
    scores = run_evaluation(
        questions=questions,
        answers=answers,
        contexts=contexts,
        ground_truths=ground_truths if ground_truths else None,
    )

    print("\n=== RAGAS Evaluation Results ===")
    for metric, score in scores.items():
        print(f"  {metric}: {score:.4f}")

    if args.output:
        with open(args.output, "w") as f:
            json.dump(scores, f, indent=2)
        logger.info("Results saved to %s", args.output)


if __name__ == "__main__":
    main()
