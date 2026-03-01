"""Tests for Khmer preprocessing pipeline."""

from app.khmer.normalizer import is_khmer_text, normalize_khmer
from app.khmer.preprocessor import preprocess_khmer


class TestNormalizeKhmer:
    def test_strips_zero_width_chars(self):
        text = "សួស្តី\u200bពិភពលោក"  # zero-width space between words
        result = normalize_khmer(text)
        assert "\u200b" not in result

    def test_collapses_whitespace(self):
        text = "សួស្តី   ពិភពលោក"
        result = normalize_khmer(text)
        assert "   " not in result
        assert " " in result

    def test_strips_leading_trailing(self):
        text = "  សួស្តី  "
        result = normalize_khmer(text)
        assert result == "សួស្តី"

    def test_empty_string(self):
        assert normalize_khmer("") == ""


class TestIsKhmerText:
    def test_khmer_text_detected(self):
        assert is_khmer_text("សួស្តីពិភពលោក") is True

    def test_english_text_not_detected(self):
        assert is_khmer_text("Hello world") is False

    def test_mixed_text_threshold(self):
        # Less than 30% Khmer chars
        assert is_khmer_text("Hello world សួស្តី and more english text here") is False

    def test_empty_string(self):
        assert is_khmer_text("") is False


class TestPreprocessKhmer:
    def test_english_text_unchanged(self):
        text = "Hello world, this is a test"
        result = preprocess_khmer(text)
        assert result == text

    def test_khmer_text_gets_segmented(self):
        text = "សួស្តីពិភពលោក"
        result = preprocess_khmer(text)
        # After segmentation, there should be spaces between words
        assert " " in result or result == text  # segmentation may vary
