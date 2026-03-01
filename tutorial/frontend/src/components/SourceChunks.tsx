import { useState } from "react";
import type { SourceChunk } from "../api";

function SourceChunks({ sources }: { sources: SourceChunk[] }) {
  const [activeIndex, setActiveIndex] = useState<number | null>(null);

  const togglePill = (idx: number) => {
    setActiveIndex(activeIndex === idx ? null : idx);
  };

  const active = activeIndex !== null ? sources[activeIndex] : null;

  return (
    <div className="source-chunks">
      <div className="source-pills">
        {sources.map((source, idx) => (
          <button
            key={source.id}
            className={`source-pill ${activeIndex === idx ? "active" : ""}`}
            onClick={() => togglePill(idx)}
            title={source.search_type}
          >
            {idx + 1}
          </button>
        ))}
      </div>

      {active && (
        <div className="source-expanded-card">
          <div className="source-card-header">
            <span className="source-filename">
              {(active.metadata?.file_name as string) || `Source ${activeIndex! + 1}`}
            </span>
            <span className="source-type-badge">{active.search_type}</span>
            <span className="source-score-text">
              {active.score.toFixed(3)}
            </span>
          </div>
          <div className="source-text">{active.text}</div>
        </div>
      )}
    </div>
  );
}

export default SourceChunks;
