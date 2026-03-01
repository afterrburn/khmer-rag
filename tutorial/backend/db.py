"""Database connection and schema initialization using raw psycopg2.

Educational note: We use psycopg2 (sync) with raw SQL instead of an ORM or
async driver. This keeps the database layer transparent — you can see every
SQL statement that powers the RAG system.
"""

import psycopg2
from config import settings

_INIT_SQL = """
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS tutorial_documents (
    id          SERIAL PRIMARY KEY,
    filename    TEXT NOT NULL,
    chunks_count INTEGER DEFAULT 0,
    enabled     BOOLEAN DEFAULT TRUE,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS tutorial_chunks (
    id          SERIAL PRIMARY KEY,
    text        TEXT NOT NULL,
    embedding   vector(1024) NOT NULL,
    metadata    JSONB DEFAULT '{}',
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

ALTER TABLE tutorial_chunks
    ADD COLUMN IF NOT EXISTS document_id INTEGER
    REFERENCES tutorial_documents(id) ON DELETE CASCADE;

CREATE INDEX IF NOT EXISTS idx_tutorial_chunks_embedding
    ON tutorial_chunks USING hnsw (embedding vector_cosine_ops)
    WITH (m = 16, ef_construction = 64);

ALTER TABLE tutorial_chunks
    ADD COLUMN IF NOT EXISTS tsv tsvector
    GENERATED ALWAYS AS (to_tsvector('simple', text)) STORED;

CREATE INDEX IF NOT EXISTS idx_tutorial_chunks_tsv
    ON tutorial_chunks USING gin(tsv);
"""


def get_connection():
    """Return a new psycopg2 connection."""
    return psycopg2.connect(settings.pg_dsn)


def init_db():
    """Create the tutorial_chunks table and indexes if they don't exist."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(_INIT_SQL)
        conn.commit()
    finally:
        conn.close()
