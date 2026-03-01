"""Document loaders — PDF (via pymupdf) and plain text files.

Each loader returns a list of dicts with 'text' and 'metadata' keys.
"""

from pathlib import Path

import pymupdf


def load_pdf(path: str | Path) -> list[dict]:
    """Extract text from each page of a PDF file."""
    path = Path(path)
    doc = pymupdf.open(str(path))
    pages = []
    for page_num, page in enumerate(doc, start=1):
        text = page.get_text()
        if text.strip():
            pages.append(
                {
                    "text": text,
                    "metadata": {
                        "source": path.name,
                        "page": page_num,
                    },
                }
            )
    doc.close()
    return pages


def load_text(path: str | Path) -> list[dict]:
    """Read a plain text file as a single document."""
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    return [{"text": text, "metadata": {"source": path.name}}]


def load_file(path: str | Path) -> list[dict]:
    """Auto-detect file type and load accordingly."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return load_pdf(path)
    elif suffix in (".txt", ".md"):
        return load_text(path)
    else:
        raise ValueError(f"Unsupported file type: {suffix}")
