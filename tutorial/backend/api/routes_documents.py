"""Document management endpoints — list, toggle, delete."""

from db import get_connection
from fastapi import APIRouter, HTTPException

from api.schemas import ChunkInfo, DocumentInfo, DocumentToggleRequest
from pipeline.store import get_chunks_by_document

router = APIRouter()


@router.get("/api/documents", response_model=list[DocumentInfo])
def list_documents():
    """List all uploaded documents."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, filename, chunks_count, enabled, created_at
                FROM tutorial_documents
                ORDER BY created_at DESC
                """
            )
            rows = cur.fetchall()
            return [
                DocumentInfo(
                    id=row[0],
                    filename=row[1],
                    chunks_count=row[2],
                    enabled=row[3],
                    created_at=row[4],
                )
                for row in rows
            ]
    finally:
        conn.close()


@router.patch("/api/documents/{doc_id}", response_model=DocumentInfo)
def toggle_document(doc_id: int, body: DocumentToggleRequest):
    """Toggle a document's enabled status."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE tutorial_documents
                SET enabled = %s
                WHERE id = %s
                RETURNING id, filename, chunks_count, enabled, created_at
                """,
                (body.enabled, doc_id),
            )
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Document not found")
            conn.commit()
            return DocumentInfo(
                id=row[0],
                filename=row[1],
                chunks_count=row[2],
                enabled=row[3],
                created_at=row[4],
            )
    finally:
        conn.close()


@router.get("/api/documents/{doc_id}/chunks", response_model=list[ChunkInfo])
def list_document_chunks(doc_id: int):
    """Return all chunks for a document."""
    chunks = get_chunks_by_document(doc_id)
    if not chunks:
        # Verify the document exists
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id FROM tutorial_documents WHERE id = %s", (doc_id,)
                )
                if not cur.fetchone():
                    raise HTTPException(status_code=404, detail="Document not found")
        finally:
            conn.close()
    return [ChunkInfo(**c) for c in chunks]


@router.delete("/api/documents/{doc_id}")
def delete_document(doc_id: int):
    """Delete a document and all its chunks (cascading)."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM tutorial_documents WHERE id = %s RETURNING id",
                (doc_id,),
            )
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Document not found")
            conn.commit()
            return {"message": f"Document {doc_id} deleted"}
    finally:
        conn.close()
