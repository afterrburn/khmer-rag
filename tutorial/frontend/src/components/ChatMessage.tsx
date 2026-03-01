import SourceChunks from "./SourceChunks";
import type { SourceChunk } from "../api";

interface ChatMessageProps {
  role: "user" | "assistant";
  content: string;
  sources?: SourceChunk[];
}

function ChatMessage({ role, content, sources }: ChatMessageProps) {
  return (
    <div className={`chat-message ${role}`}>
      {role === "assistant" && (
        <div className="message-badge">
          <span className="badge-dot" />
          AI
        </div>
      )}
      <div className="message-bubble">{content}</div>
      {sources && sources.length > 0 && <SourceChunks sources={sources} />}
    </div>
  );
}

export default ChatMessage;
