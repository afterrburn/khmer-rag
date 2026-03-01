import { useState, useRef, useEffect, useCallback } from "react";
import type { KeyboardEvent } from "react";
import ChatMessage from "../components/ChatMessage";
import { queryRag, type SourceChunk } from "../api";

interface Message {
  role: "user" | "assistant";
  content: string;
  sources?: SourceChunk[];
}

const SUGGESTIONS = [
  "What documents have been uploaded?",
  "Summarize the main topics",
  "Search for key concepts",
];

function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  const autoResize = useCallback(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 150) + "px";
  }, []);

  const submitQuery = useCallback(
    async (query: string) => {
      if (!query || isLoading) return;

      setInput("");
      if (textareaRef.current) {
        textareaRef.current.style.height = "auto";
      }
      setMessages((prev) => [...prev, { role: "user", content: query }]);
      setIsLoading(true);

      try {
        const response = await queryRag(query);
        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            content: response.answer,
            sources: response.sources,
          },
        ]);
      } catch (err) {
        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            content: `Error: ${err instanceof Error ? err.message : "Something went wrong"}`,
          },
        ]);
      } finally {
        setIsLoading(false);
      }
    },
    [isLoading]
  );

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submitQuery(input.trim());
    }
  };

  return (
    <div className="page chat-page">
      <div className="messages">
        {messages.length === 0 && !isLoading ? (
          <div className="empty-state">
            <div>
              <div className="empty-state-title">Ask anything about your documents</div>
              <div className="empty-state-subtitle">
                Upload documents first, then ask questions here.
              </div>
            </div>
            <div className="suggestion-chips">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  className="suggestion-chip"
                  onClick={() => submitQuery(s)}
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="messages-inner">
            {messages.map((msg, i) => (
              <ChatMessage key={i} {...msg} />
            ))}
            {isLoading && (
              <div className="chat-message assistant">
                <div className="message-badge">
                  <span className="badge-dot" />
                  AI
                </div>
                <div className="loading-dots">
                  <span />
                  <span />
                  <span />
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      <div className="chat-input-bar">
        <div className="chat-input-inner">
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => {
              setInput(e.target.value);
              autoResize();
            }}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question..."
            disabled={isLoading}
            rows={1}
          />
          <button
            className="send-btn"
            onClick={() => submitQuery(input.trim())}
            disabled={isLoading || !input.trim()}
            aria-label="Send"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="22" y1="2" x2="11" y2="13" />
              <polygon points="22 2 15 22 11 13 2 9 22 2" />
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
}

export default ChatPage;
