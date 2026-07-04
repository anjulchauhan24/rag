import { useEffect, useState } from "react";
import { getStats, reindex, checkHealth } from "../api";

export default function StatusStrip() {
  const [stats, setStats] = useState(null);
  const [healthy, setHealthy] = useState(null);
  const [reindexing, setReindexing] = useState(false);

  async function refresh() {
    try {
      const [s, h] = await Promise.all([getStats(), checkHealth()]);
      setStats(s);
      setHealthy(h.status === "healthy");
    } catch {
      setHealthy(false);
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  async function handleReindex() {
    if (reindexing) return;
    setReindexing(true);
    try {
      await reindex();
      await refresh();
    } finally {
      setReindexing(false);
    }
  }

  return (
    <div className="border-t border-border bg-panel px-6 py-3 flex items-center justify-between text-xs font-mono text-muted">
      <div className="flex items-center gap-5">
        <span className="flex items-center gap-2">
          <span
            className={`w-1.5 h-1.5 rounded-full ${
              healthy ? "bg-resolved" : "bg-critical"
            }`}
          />
          {healthy === null ? "checking..." : healthy ? "online" : "offline"}
        </span>

        {stats && (
          <>
            <span>{stats.total_documents} tickets indexed</span>
            <span>{stats.embedding_model}</span>
            <span>{stats.llm_model}</span>
          </>
        )}
      </div>

      <button
        onClick={handleReindex}
        disabled={reindexing}
        className="uppercase tracking-wider text-signal hover:text-signalDim disabled:opacity-40 transition-colors"
      >
        {reindexing ? "reindexing..." : "reindex kb"}
      </button>
    </div>
  );
}
