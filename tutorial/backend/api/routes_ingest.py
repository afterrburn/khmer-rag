"""Upload endpoint — receives a file, runs the full ingestion pipeline."""

import tempfile
from pathlib import Path

from db import get_connection
from fastapi import APIRouter, HTTPException, UploadFile
from khmer import is_khmer_text, normalize_khmer, segment_khmer
from pipeline.chunker import chunk_text
from pipeline.embedder import embed_texts
from pipeline.loader import load_file
from pipeline.store import insert_chunks

from api.schemas import UploadResponse

router = APIRouter()


@router.post("/api/upload", response_model=UploadResponse)
def upload_document(file: UploadFile):
    """Upload a document (PDF or text) and ingest it into the RAG system.

    Pipeline steps:
    1. Save uploaded file to a temp location
    2. Load text from the file
    3. Khmer preprocessing (normalize + segment)
    4. Chunk into overlapping pieces
    5. Embed each chunk with BGE-M3
    6. Store chunks + embeddings in pgvector
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    suffix = Path(file.filename).suffix.lower()
    if suffix not in (".pdf", ".txt", ".md"):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {suffix}. Use .pdf, .txt, or .md",
        )

    # Step 1: Save to temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = file.file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        # Step 2: Load text
        documents = load_file(tmp_path)

        all_chunks = []
        all_metadata = []

        for doc in documents:
            text = doc["text"]

            # Step 3: Khmer preprocessing
            text = normalize_khmer(text)
            if is_khmer_text(text):
                text = segment_khmer(text)

            # Step 4: Chunk
            chunks = chunk_text(text)
            for chunk in chunks:
                all_chunks.append(chunk)
                all_metadata.append({**doc["metadata"], "original_file": file.filename})

        if not all_chunks:
            raise HTTPException(status_code=400, detail="No text content found in the file")

        # Step 5: Embed
        embeddings = embed_texts(all_chunks)

        # Step 6: Register document and store chunks
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO tutorial_documents (filename, chunks_count)
                    VALUES (%s, %s)
                    RETURNING id
                    """,
                    (file.filename, len(all_chunks)),
                )
                document_id = cur.fetchone()[0]
            conn.commit()
        finally:
            conn.close()

        count = insert_chunks(all_chunks, embeddings, all_metadata, document_id=document_id)

        return UploadResponse(
            filename=file.filename,
            chunks_created=count,
            message=f"Successfully ingested {count} chunks from {file.filename}",
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        Path(tmp_path).unlink(missing_ok=True)
