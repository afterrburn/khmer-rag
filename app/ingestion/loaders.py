"""Document loaders for mixed format ingestion (PDF, text, web/HTML)."""

from pathlib import Path

from llama_index.core import Document, SimpleDirectoryReader
from llama_index.readers.file import FlatReader


def load_directory(path: str | Path, recursive: bool = True) -> list[Document]:
    """Load all supported documents from a directory.

    Supports: .txt, .md, .pdf, .html, .htm
    Uses SimpleDirectoryReader which auto-detects file types.
    """
    reader = SimpleDirectoryReader(
        input_dir=str(path),
        recursive=recursive,
        required_exts=[".txt", ".md", ".pdf", ".html", ".htm"],
    )
    return reader.load_data()


def load_text_file(path: str | Path) -> list[Document]:
    """Load a single text/markdown file."""
    reader = FlatReader()
    return reader.load_data(Path(path))


def load_text(text: str, metadata: dict | None = None) -> list[Document]:
    """Create a document from raw text string."""
    return [Document(text=text, metadata=metadata or {})]
