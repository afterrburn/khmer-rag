import { useEffect } from "react";
import type { ChunkInfo } from "../api";

interface ChunkViewerModalProps {
  filename: string;
  chunks: ChunkInfo[];
  onClose: () => void;
}

function ChunkViewerModal({ filename, chunks, onClose }: ChunkViewerModalProps) {
  useEffect(() => {
    const handleKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    document.addEventListener("keydown", handleKey);
    return () => document.removeEventListener("keydown", handleKey);
  }, [onClose]);

  return (
    <div className="chunk-modal-backdrop" onClick={onClose}>
      <div className="chunk-modal" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div className="chunk-modal-header">
          <div className="chunk-modal-header-text">
            <h2 className="chunk-modal-title">{filename}</h2>
            <span className="chunk-modal-count">
              {chunks.length} chunk{chunks.length !== 1 && "s"}
            </span>
          </div>
          <button className="chunk-modal-close" onClick={onClose} title="Close">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
        </div>

        {/* Body */}
        <div className="chunk-modal-body">
          {chunks.length === 0 ? (
            <p className="chunk-modal-empty">No chunks found for this document.</p>
          ) : (
            chunks.map((chunk, i) => (
              <div key={chunk.id} className="chunk-card">
                <div className="chunk-card-header">
                  <span className="chunk-card-number">#{i + 1}</span>
                  <span className="chunk-card-id">ID {chunk.id}</span>
                </div>
                <p className="chunk-card-text">{chunk.text}</p>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}

export default ChunkViewerModal;
