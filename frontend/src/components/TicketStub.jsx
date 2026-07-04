const statusColor = {
  Resolved: "bg-resolved",
  Open: "bg-pending",
  "In Progress": "bg-pending",
  Escalated: "bg-critical",
};

const priorityColor = {
  Critical: "text-critical border-critical/40",
  High: "text-signal border-signal/40",
  Medium: "text-pending border-pending/40",
  Low: "text-muted border-border",
};

export default function TicketStub({ ticket }) {
  const dot = statusColor[ticket.status] || "bg-muted";
  const priorityClasses =
    priorityColor[ticket.priority] || "text-muted border-border";

  return (
    <div className="relative bg-panelAlt border border-border rounded-sm overflow-hidden">
      {/* perforated tear line */}
      <div className="h-3 stub-edge" />

      <div className="p-4">
        <div className="flex items-center justify-between mb-2">
          <span className="font-mono text-xs text-muted tracking-wider">
            {ticket.ticket_id}
          </span>
          <span className="flex items-center gap-1.5">
            <span className={`w-2 h-2 rounded-full ${dot}`} />
            <span className="text-xs text-muted">{ticket.status}</span>
          </span>
        </div>

        <h3 className="font-display font-semibold text-lg leading-tight uppercase tracking-wide text-text mb-2">
          {ticket.subject}
        </h3>

        <p className="text-sm text-muted leading-relaxed mb-3">
          {ticket.snippet}
        </p>

        <div className="flex items-center justify-between text-xs">
          <span className={`px-2 py-0.5 rounded-sm border font-mono ${priorityClasses}`}>
            {ticket.priority}
          </span>
          <span className="font-mono text-muted">
            {ticket.category}
          </span>
        </div>

        {ticket.relevance !== null && ticket.relevance !== undefined && (
          <div className="mt-3">
            <div className="h-1 bg-border rounded-full overflow-hidden">
              <div
                className="h-full bg-signal"
                style={{ width: `${Math.round(ticket.relevance * 100)}%` }}
              />
            </div>
            <span className="text-[10px] font-mono text-muted">
              match {Math.round(ticket.relevance * 100)}%
            </span>
          </div>
        )}
      </div>
    </div>
  );
}
