"""Tests for retrieval components."""

from app.retrieval.prompts import KHMER_QA_PROMPT


class TestPrompts:
    def test_qa_prompt_has_placeholders(self):
        # Verify the prompt template has the expected placeholders
        template_str = KHMER_QA_PROMPT.template
        assert "{context_str}" in template_str
        assert "{query_str}" in template_str

    def test_qa_prompt_mentions_khmer(self):
        template_str = KHMER_QA_PROMPT.template
        assert "Khmer" in template_str
