import khmernltk


def segment_khmer(text: str) -> str:
    """Insert spaces between Khmer words using khmernltk.

    Khmer script has no spaces between words. This segmentation step is critical
    for downstream tokenizers (e.g., SentencePiece in BGE-M3) to identify word
    boundaries and produce meaningful embeddings.
    """
    words = khmernltk.word_tokenize(text)
    return " ".join(words)
