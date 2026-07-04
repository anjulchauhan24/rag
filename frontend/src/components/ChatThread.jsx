import { useState, useRef, useEffect } from "react";
import { askQuestion } from "../api";

export default function ChatThread({ onSourcesUpdate }) {
  const [history, setHistory] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [history, loading]);

  async function handleSubmit(e) {
    e.preventDefault();
    const question = input.trim();
    if (!question || loading) return;

    setInput("");
    setError(null);
    setHistory((h) => [...h, { role: "user", text: question }]);
    setLoading(true);

    try {
      const result = await askQuestion(question);
      setHistory((h) => [
        ...h,
        { role: "assistant", text: result.answer, time: result.time_taken_sec },
      ]);
      onSourcesUpdate(result.sources || []);
    } catch (err) {
      const message =
        err.response?.data?.detail || "Couldn't reach the RAG backend.";
      setError(message);
      setHistory((h) => h.slice(0, -1)); // remove the pending user line
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto stub-rail px-6 py-6 space-y-5">
        {history.length === 0 && (
          <div className="text-muted text-sm font-mono border border-dashed border-border rounded-sm p-4">
            &gt; no questions asked yet. try something like{" "}
            <span className="text-text">"VPN keeps disconnecting"</span>
          </div>
        )}

        {history.map((msg, i) =>
          msg.role === "user" ? (
            <div key={i} className="font-mono text-sm">
              <span className="text-signal">$ ask&gt;</span>{" "}
              <span className="text-text">{msg.text}</span>
            </div>
          ) : (
            <div
              key={i}
              className="bg-panelAlt border border-border rounded-sm p-4 whitespace-pre-wrap text-sm leading-relaxed"
            >
              {msg.text}
              {msg.time !== undefined && (
                <div className="mt-2 text-[10px] font-mono text-muted">
                  resolved in {msg.time}s
                </div>
              )}
            </div>
          )
        )}

        {loading && (
          <div className="font-mono text-sm text-muted">
            searching knowledge base
            <span className="cursor-blink">_</span>
          </div>
        )}

        {error && (
          <div className="border border-critical/40 text-critical text-sm rounded-sm p-3 font-mono">
            error: {error}
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      <form
        onSubmit={handleSubmit}
        className="border-t border-border p-4 flex items-center gap-3"
      >
        <span className="font-mono text-signal text-sm">$ ask&gt;</span>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="describe the issue..."
          disabled={loading}
          className="flex-1 bg-transparent font-mono text-sm text-text placeholder:text-muted outline-none disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="font-display text-xs uppercase tracking-wider px-4 py-2 bg-signal text-ink rounded-sm disabled:opacity-30 disabled:cursor-not-allowed hover:bg-signalDim transition-colors"
        >
          Send
        </button>
      </form>
    </div>
  );
}
