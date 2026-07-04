import { useState } from "react";
import ChatThread from "./components/ChatThread";
import TicketStub from "./components/TicketStub";
import StatusStrip from "./components/StatusStrip";

export default function App() {
  const [sources, setSources] = useState([]);

  return (
    <div className="h-screen flex flex-col bg-ink">
      <header className="border-b border-border px-6 py-4 flex items-center justify-between">
        <div>
          <p className="font-mono text-[11px] text-signal uppercase tracking-[0.2em]">
            IT Helpdesk / Retrieval Console
          </p>
          <h1 className="font-display font-extrabold text-3xl uppercase tracking-tight text-text">
            DESK<span className="text-signal">/</span>RAG
          </h1>
        </div>
        <div className="font-mono text-xs text-muted text-right hidden sm:block">
          knowledge base search
          <br />
          for internal support tickets
        </div>
      </header>

      <main className="flex-1 flex overflow-hidden">
        {/* Left: ask panel */}
        <section className="flex-1 flex flex-col border-r border-border min-w-0">
          <ChatThread onSourcesUpdate={setSources} />
        </section>

        {/* Right: retrieved ticket stubs */}
        <aside className="w-[380px] hidden lg:flex flex-col overflow-hidden">
          <div className="px-5 py-4 border-b border-border">
            <p className="font-mono text-[11px] text-muted uppercase tracking-[0.15em]">
              Retrieved Tickets
            </p>
          </div>
          <div className="flex-1 overflow-y-auto stub-rail p-4 space-y-4">
            {sources.length === 0 ? (
              <p className="text-sm text-muted font-mono px-1">
                sources for the last answer will show up here.
              </p>
            ) : (
              sources.map((ticket) => (
                <TicketStub key={ticket.ticket_id} ticket={ticket} />
              ))
            )}
          </div>
        </aside>
      </main>

      <StatusStrip />
    </div>
  );
}
