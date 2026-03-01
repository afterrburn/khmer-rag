"""Khmer Unicode normalization.

Adapted from app/khmer/normalizer.py — standalone version with no framework deps.
"""

import re
import unicodedata

# Zero-width characters common in Khmer text that break segmentation
ZERO_WIDTH_CHARS = re.compile(r"[\u200b\u200c\u200d\u200e\u200f\ufeff]")

# Khmer Unicode range: U+1780-U+17FF (main block), U+19E0-U+19FF (symbols)
KHMER_RANGE = re.compile(r"[\u1780-\u17ff\u19e0-\u19ff]")


def normalize_khmer(text: str) -> str:
    """Normalize Khmer Unicode text for consistent processing.

    Steps:
    1. NFC normalization — compose precomposed characters
    2. Strip zero-width characters that interfere with segmentation
    3. Collapse whitespace
    """
    text = unicodedata.normalize("NFC", text)
    text = ZERO_WIDTH_CHARS.sub("", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def is_khmer_text(text: str) -> bool:
    """Detect if text contains significant Khmer content (>30% Khmer chars)."""
    if not text:
        return False
    khmer_chars = len(KHMER_RANGE.findall(text))
    return khmer_chars / len(text) > 0.3
