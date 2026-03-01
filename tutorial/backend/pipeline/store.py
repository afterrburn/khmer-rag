"""pgvector store — insert and search chunks with raw SQL.

Educational note: This is the heart of vector search. We store each chunk's
embedding in a pgvector column and use cosine distance (<=> operator) for
semantic similarity. The tsvector column enables keyword-based (sparse) search.
"""

import json

from db import get_connection


def insert_chunks(
    texts: list[str],
    embeddings: list[list[float]],
    metadata: list[dict] | None = None,
    document_id: int | None = None,
) -> int:
    """Insert text chunks with their embeddings into tutorial_chunks.

    Returns the number of rows inserted.
    """
    if metadata is None:
        metadata = [{}] * len(texts)

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            for text, emb, meta in zip(texts, embeddings, metadata):
                cur.execute(
                    """
                    INSERT INTO tutorial_chunks (text, embedding, metadata, document_id)
                    VALUES (%s, %s::vector, %s, %s)
                    """,
                    (text, str(emb), json.dumps(meta), document_id),
                )
        conn.commit()
        return len(texts)
    finally:
        conn.close()


def search_dense(query_embedding: list[float], top_k: int = 5) -> list[dict]:
    """Cosine similarity search using the pgvector <=> operator.

    Only returns chunks from enabled documents.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.id, c.text, c.metadata,
                       1 - (c.embedding <=> %s::vector) AS score
                FROM tutorial_chunks c
                LEFT JOIN tutorial_documents d ON c.document_id = d.id
                WHERE d.enabled IS NOT FALSE
                ORDER BY c.embedding <=> %s::vector
                LIMIT %s
                """,
                (str(query_embedding), str(query_embedding), top_k),
            )
            rows = cur.fetchall()
            return [
                {
                    "id": row[0],
                    "text": row[1],
                    "metadata": row[2],
                    "score": float(row[3]),
                }
                for row in rows
            ]
    finally:
        conn.close()


def get_chunks_by_document(document_id: int) -> list[dict]:
    """Return all chunks for a given document (without embeddings)."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, text, metadata, created_at
                FROM tutorial_chunks
                WHERE document_id = %s
                ORDER BY id
                """,
                (document_id,),
            )
            rows = cur.fetchall()
            return [
                {
                    "id": row[0],
                    "text": row[1],
                    "metadata": row[2],
                    "created_at": row[3],
                }
                for row in rows
            ]
    finally:
        conn.close()


def search_sparse(query_text: str, top_k: int = 3) -> list[dict]:
    """Keyword search using PostgreSQL tsvector full-text search.

    Only returns chunks from enabled documents.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.id, c.text, c.metadata,
                       ts_rank(c.tsv, plainto_tsquery('simple', %s)) AS score
                FROM tutorial_chunks c
                LEFT JOIN tutorial_documents d ON c.document_id = d.id
                WHERE c.tsv @@ plainto_tsquery('simple', %s)
                  AND d.enabled IS NOT FALSE
                ORDER BY score DESC
                LIMIT %s
                """,
                (query_text, query_text, top_k),
            )
            rows = cur.fetchall()
            return [
                {
                    "id": row[0],
                    "text": row[1],
                    "metadata": row[2],
                    "score": float(row[3]),
                }
                for row in rows
            ]
    finally:
        conn.close()
