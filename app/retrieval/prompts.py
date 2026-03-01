"""Khmer-aware prompt templates for RAG generation."""

from llama_index.core import PromptTemplate

KHMER_QA_PROMPT = PromptTemplate(
    """\
You are a helpful assistant that answers questions about Khmer-language documents.
Answer in the same language as the question (Khmer or English).
Use ONLY the provided context to answer. If the context does not contain
sufficient information to answer, say so clearly.

Context:
{context_str}

Question: {query_str}

Answer:"""
)

KHMER_REFINE_PROMPT = PromptTemplate(
    """\
The original question is: {query_str}
We have an existing answer: {existing_answer}
We have the opportunity to refine the answer with additional context below.
{context_msg}
Given the new context, refine the original answer to better address the question.
If the context is not useful, return the original answer.
Answer in the same language as the question."""
)
