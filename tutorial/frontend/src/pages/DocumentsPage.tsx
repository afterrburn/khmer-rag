import { useEffect, useState, useCallback } from "react";
import {
  fetchDocuments,
  fetchDocumentChunks,
  toggleDocument,
  deleteDocument,
  type Document,
  type ChunkInfo,
} from "../api";
import ChunkViewerModal from "../components/ChunkViewerModal";

const FILE_ICONS: Record<string, { icon: string; color: string; bg: string }> = {
  ".pdf": { icon: "PDF", color: "#c0392b", bg: "#fdf2f2" },
  ".txt": { icon: "TXT", color: "#2d6a4f", bg: "#f0fdf4" },
  ".md": { icon: "MD", color: "#5b21b6", bg: "#f5f3ff" },
};

function getFileType(filename: string) {
  const ext = filename.slice(filename.lastIndexOf(".")).toLowerCase();
  return FILE_ICONS[ext] || { icon: "DOC", color: "#64748b", bg: "#f8fafc" };
}

function formatRelativeDate(dateStr: string) {
  const date = new Date(dateStr);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  const diffHours = Math.floor(diffMs / 3600000);
  const diffDays = Math.floor(diffMs / 86400000);

  if (diffMins < 1) return "Just now";
  if (diffMins < 60) return `${diffMins}m ago`;
  if (diffHours < 24) return `${diffHours}h ago`;
  if (diffDays < 7) return `${diffDays}d ago`;
  return date.toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
    year: date.getFullYear() !== now.getFullYear() ? "numeric" : undefined,
  });
}

function DocumentsPage() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [togglingId, setTogglingId] = useState<number | null>(null);
  const [viewingDoc, setViewingDoc] = useState<Document | null>(null);
  const [chunks, setChunks] = useState<ChunkInfo[]>([]);
  const [chunksLoading, setChunksLoading] = useState(false);

  const load = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const docs = await fetchDocuments();
      setDocuments(docs);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to load documents"
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleToggle = async (doc: Document) => {
    setTogglingId(doc.id);
    try {
      const updated = await toggleDocument(doc.id, !doc.enabled);
      setDocuments((prev) =>
        prev.map((d) => (d.id === updated.id ? updated : d))
      );
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to toggle document"
      );
    } finally {
      setTogglingId(null);
    }
  };

  const handleDelete = async (doc: Document) => {
    if (!confirm(`Delete "${doc.filename}" and all its chunks?`)) return;
    setDeletingId(doc.id);
    try {
      await deleteDocument(doc.id);
      setDocuments((prev) => prev.filter((d) => d.id !== doc.id));
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to delete document"
      );
    } finally {
      setDeletingId(null);
    }
  };

  const handleView = async (doc: Document) => {
    setChunksLoading(true);
    setViewingDoc(doc);
    try {
      const data = await fetchDocumentChunks(doc.id);
      setChunks(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to load chunks"
      );
      setViewingDoc(null);
    } finally {
      setChunksLoading(false);
    }
  };

  const totalChunks = documents.reduce((s, d) => s + d.chunks_count, 0);
  const enabledCount = documents.filter((d) => d.enabled).length;

  return (
    <div className="page doc-page-root">
      {/* Header */}
      <header className="doc-header">
        <div className="doc-header-inner">
          <div className="doc-header-text">
            <h1 className="doc-title">Document Archive</h1>
            <p className="doc-subtitle">
              Your knowledge base for Khmer RAG retrieval
            </p>
          </div>
          {documents.length > 0 && (
            <div className="doc-stats">
              <div className="doc-stat">
                <span className="doc-stat-value">{documents.length}</span>
                <span className="doc-stat-label">Documents</span>
              </div>
              <div className="doc-stat-divider" />
              <div className="doc-stat">
                <span className="doc-stat-value">{totalChunks}</span>
                <span className="doc-stat-label">Chunks</span>
              </div>
              <div className="doc-stat-divider" />
              <div className="doc-stat">
                <span className="doc-stat-value">{enabledCount}</span>
                <span className="doc-stat-label">Active</span>
              </div>
            </div>
          )}
        </div>
      </header>

      {/* Error toast */}
      {error && (
        <div className="doc-error-banner">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="12" cy="12" r="10" />
            <line x1="15" y1="9" x2="9" y2="15" />
            <line x1="9" y1="9" x2="15" y2="15" />
          </svg>
          <span>{error}</span>
          <button onClick={() => setError(null)} className="doc-error-dismiss">&times;</button>
        </div>
      )}

      {/* Content */}
      <div className="doc-content">
        {loading ? (
          <div className="doc-loading">
            <div className="doc-loading-stack">
              {[0, 1, 2].map((i) => (
                <div
                  key={i}
                  className="doc-skeleton"
                  style={{ animationDelay: `${i * 0.12}s` }}
                />
              ))}
            </div>
          </div>
        ) : documents.length === 0 ? (
          <div className="doc-empty">
            <div className="doc-empty-illustration">
              <svg width="120" height="120" viewBox="0 0 120 120" fill="none">
                <rect x="25" y="10" width="70" height="90" rx="6" fill="#f0ebe3" stroke="#c9b99a" strokeWidth="1.5" />
                <rect x="30" y="15" width="60" height="80" rx="4" fill="#faf6f0" stroke="#d4c5a9" strokeWidth="1" />
                <line x1="40" y1="35" x2="80" y2="35" stroke="#d4c5a9" strokeWidth="2" strokeLinecap="round" />
                <line x1="40" y1="45" x2="75" y2="45" stroke="#e0d5c3" strokeWidth="2" strokeLinecap="round" />
                <line x1="40" y1="55" x2="70" y2="55" stroke="#e0d5c3" strokeWidth="2" strokeLinecap="round" />
                <line x1="40" y1="65" x2="65" y2="65" stroke="#eae2d4" strokeWidth="2" strokeLinecap="round" />
                <circle cx="85" cy="85" r="22" fill="#faf6f0" stroke="#c9b99a" strokeWidth="1.5" />
                <line x1="78" y1="85" x2="92" y2="85" stroke="#c9b99a" strokeWidth="2.5" strokeLinecap="round" />
                <line x1="85" y1="78" x2="85" y2="92" stroke="#c9b99a" strokeWidth="2.5" strokeLinecap="round" />
              </svg>
            </div>
            <h2 className="doc-empty-title">No documents yet</h2>
            <p className="doc-empty-text">
              Upload your first Khmer document to begin building
              <br />
              your retrieval knowledge base.
            </p>
            <a href="/upload" className="doc-empty-cta">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                <polyline points="17 8 12 3 7 8" />
                <line x1="12" y1="3" x2="12" y2="15" />
              </svg>
              Upload a document
            </a>
          </div>
        ) : (
          <div className="doc-list">
            {documents.map((doc, i) => {
              const ft = getFileType(doc.filename);
              const isDeleting = deletingId === doc.id;
              const isToggling = togglingId === doc.id;

              return (
                <div
                  key={doc.id}
                  className={`doc-card${!doc.enabled ? " doc-card--muted" : ""}${isDeleting ? " doc-card--removing" : ""}`}
                  style={{ animationDelay: `${i * 0.06}s` }}
                >
                  {/* File type badge */}
                  <div
                    className="doc-card-badge"
                    style={{ color: ft.color, background: ft.bg }}
                  >
                    {ft.icon}
                  </div>

                  {/* Info */}
                  <div className="doc-card-body">
                    <span className="doc-card-name">{doc.filename}</span>
                    <span className="doc-card-detail">
                      {doc.chunks_count} chunk{doc.chunks_count !== 1 && "s"}
                      <span className="doc-card-dot" />
                      {formatRelativeDate(doc.created_at)}
                      {!doc.enabled && (
                        <span className="doc-card-disabled-tag">Disabled</span>
                      )}
                    </span>
                  </div>

                  {/* Actions */}
                  <div className="doc-card-actions">
                    <button
                      className="doc-view"
                      onClick={() => handleView(doc)}
                      title="View chunks"
                    >
                      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
                        <circle cx="12" cy="12" r="3" />
                      </svg>
                    </button>

                    <label
                      className={`doc-toggle${isToggling ? " doc-toggle--busy" : ""}`}
                    >
                      <input
                        type="checkbox"
                        checked={doc.enabled}
                        onChange={() => handleToggle(doc)}
                        disabled={isToggling}
                      />
                      <span className="doc-toggle-track">
                        <span className="doc-toggle-thumb" />
                      </span>
                    </label>

                    <button
                      className="doc-delete"
                      onClick={() => handleDelete(doc)}
                      disabled={isDeleting}
                      title="Delete document"
                    >
                      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <polyline points="3 6 5 6 21 6" />
                        <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
                      </svg>
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
      {/* Chunk viewer modal */}
      {viewingDoc && !chunksLoading && (
        <ChunkViewerModal
          filename={viewingDoc.filename}
          chunks={chunks}
          onClose={() => {
            setViewingDoc(null);
            setChunks([]);
          }}
        />
      )}
    </div>
  );
}

export default DocumentsPage;
