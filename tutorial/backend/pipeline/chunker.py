"""Text chunker — splits documents into overlapping chunks.

Educational note: Chunking is a critical RAG step. Too-large chunks dilute
relevance; too-small chunks lose context. We split on paragraph boundaries
first, then on sentences, and finally fall back to character-level splitting.
"""

import re

from config import settings


def chunk_text(
    text: str,
    chunk_size: int = settings.CHUNK_SIZE,
    chunk_overlap: int = settings.CHUNK_OVERLAP,
) -> list[str]:
    """Split text into overlapping chunks respecting paragraph boundaries."""
    # Split into paragraphs (double newline)
    paragraphs = re.split(r"\n\s*\n", text.strip())
    paragraphs = [p.strip() for p in paragraphs if p.strip()]

    chunks: list[str] = []
    current_chunk = ""

    for para in paragraphs:
        # If adding this paragraph would exceed chunk_size, finalize current chunk
        if current_chunk and len(current_chunk) + len(para) + 1 > chunk_size:
            chunks.append(current_chunk)
            # Keep overlap from the end of the current chunk
            if chunk_overlap > 0:
                current_chunk = current_chunk[-chunk_overlap:] + " " + para
            else:
                current_chunk = para
        else:
            current_chunk = (current_chunk + "\n\n" + para).strip()

    # Don't forget the last chunk
    if current_chunk:
        chunks.append(current_chunk)

    # Handle single paragraphs that are longer than chunk_size
    final_chunks: list[str] = []
    for chunk in chunks:
        if len(chunk) <= chunk_size:
            final_chunks.append(chunk)
        else:
            # Fall back to sentence splitting
            final_chunks.extend(
                _split_long_chunk(chunk, chunk_size, chunk_overlap)
            )

    return final_chunks


def _split_long_chunk(
    text: str, chunk_size: int, chunk_overlap: int
) -> list[str]:
    """Split a long chunk by sentences, with overlap."""
    # Split on sentence boundaries (period/question/exclamation followed by space)
    sentences = re.split(r"(?<=[។.!?])\s+", text)
    chunks: list[str] = []
    current = ""

    for sentence in sentences:
        if current and len(current) + len(sentence) + 1 > chunk_size:
            chunks.append(current)
            if chunk_overlap > 0:
                current = current[-chunk_overlap:] + " " + sentence
            else:
                current = sentence
        else:
            current = (current + " " + sentence).strip()

    if current:
        chunks.append(current)

    return chunks
