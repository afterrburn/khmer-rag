"""Plain f-string QA prompt — no framework dependency.

Adapted from app/retrieval/prompts.py, using a plain string instead of
LlamaIndex's PromptTemplate.
"""


def build_qa_prompt(context: str, question: str) -> str:
    """Build the QA prompt with retrieved context and user question."""
    return f"""\
You are a helpful assistant that answers questions about Khmer-language documents.
Answer in the same language as the question (Khmer or English).
Use ONLY the provided context to answer. If the context does not contain
sufficient information to answer, say so clearly.

Context:
{context}

Question: {question}

Answer:"""
