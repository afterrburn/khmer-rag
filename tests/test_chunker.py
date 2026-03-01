"""Tests for document chunking behavior."""

from llama_index.core import Document
from llama_index.core.node_parser import SentenceSplitter


class TestSentenceSplitter:
    def test_splits_long_text(self):
        # Create a document long enough to be split
        text = "This is a test sentence. " * 100
        splitter = SentenceSplitter(chunk_size=50, chunk_overlap=10)
        doc = Document(text=text)
        nodes = splitter.get_nodes_from_documents([doc])
        assert len(nodes) > 1

    def test_preserves_short_text(self):
        text = "Short text."
        splitter = SentenceSplitter(chunk_size=512, chunk_overlap=50)
        doc = Document(text=text)
        nodes = splitter.get_nodes_from_documents([doc])
        assert len(nodes) == 1
        assert nodes[0].text == text
