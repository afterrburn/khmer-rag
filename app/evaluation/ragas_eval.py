"""RAGAS evaluation pipeline for Khmer RAG quality metrics.

Metrics:
- faithfulness: Is the answer grounded in the retrieved context?
- answer_relevancy: Does the answer address the question?
- context_precision: Are the retrieved chunks relevant?
- context_recall: Did we retrieve all needed context? (requires ground_truth)
"""

import logging

from datasets import Dataset
from ragas import evaluate
from ragas.metrics import (
    answer_relevancy,
    context_precision,
    context_recall,
    faithfulness,
)

logger = logging.getLogger(__name__)


def run_evaluation(
    questions: list[str],
    answers: list[str],
    contexts: list[list[str]],
    ground_truths: list[str] | None = None,
) -> dict:
    """Run RAGAS evaluation on RAG outputs.

    Args:
        questions: Input queries
        answers: Generated answers from RAG
        contexts: Retrieved context chunks per question
        ground_truths: Optional reference answers for context_recall

    Returns:
        Dictionary with metric scores
    """
    data = {
        "question": questions,
        "answer": answers,
        "contexts": contexts,
    }

    metrics = [faithfulness, answer_relevancy, context_precision]

    if ground_truths:
        data["ground_truth"] = ground_truths
        metrics.append(context_recall)

    dataset = Dataset.from_dict(data)
    result = evaluate(dataset=dataset, metrics=metrics)

    scores = {metric.name: float(result[metric.name]) for metric in metrics}
    logger.info("RAGAS scores: %s", scores)
    return scores
