"""Khmer word segmentation.

Adapted from app/khmer/segmenter.py — standalone version.

Khmer script has no spaces between words. This segmentation step is critical
for downstream tokenizers (e.g., SentencePiece in BGE-M3) to identify word
boundaries and produce meaningful embeddings.
"""

import khmernltk


def segment_khmer(text: str) -> str:
    """Insert spaces between Khmer words using khmernltk."""
    words = khmernltk.word_tokenize(text)
    return " ".join(words)
