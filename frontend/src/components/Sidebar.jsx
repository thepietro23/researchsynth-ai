import { useState } from "react";

function IconSearch() {
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
      <circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>
    </svg>
  );
}
function IconCheck() {
  return (
    <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
      <path d="M20 6L9 17l-5-5"/>
    </svg>
  );
}
function IconX() {
  return (
    <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
      <path d="M18 6L6 18M6 6l12 12"/>
    </svg>
  );
}
function IconTrash() {
  return (
    <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <path d="M3 6h18M8 6V4h8v2M19 6l-1 14H6L5 6"/>
    </svg>
  );
}
function IconChevron() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
      <path d="M15 18l-6-6 6-6"/>
    </svg>
  );
}

function formatTime(iso) {
  const d = new Date(iso);
  const now = new Date();
  const diff = now - d;
  if (diff < 60000)    return "Just now";
  if (diff < 3600000)  return `${Math.floor(diff / 60000)}m ago`;
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}h ago`;
  return d.toLocaleDateString("en-US", { month: "short", day: "numeric" });
}

function groupByDate(items) {
  const now = new Date();
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const yesterday = new Date(today - 86400000);
  const groups = { Today: [], Yesterday: [], Earlier: [] };
  items.forEach((item) => {
    const d = new Date(item.timestamp);
    if (d >= today)         groups.Today.push(item);
    else if (d >= yesterday) groups.Yesterday.push(item);
    else                     groups.Earlier.push(item);
  });
  return Object.fromEntries(Object.entries(groups).filter(([, v]) => v.length > 0));
}

export default function Sidebar({ isOpen, onToggle, history, activeId, onSelect, onDelete, onNewResearch }) {
  const [hoveredId, setHoveredId] = useState(null);

  if (!isOpen) return null;

  const grouped = groupByDate(history);

  return (
    <div
      className="w-[260px] shrink-0 h-full flex flex-col"
      style={{
        background: "var(--bg-surface)",
        borderRight: "1px solid var(--border)",
      }}
    >
      {/* Header */}
      <div
        className="h-[60px] px-4 flex items-center justify-between shrink-0"
        style={{ borderBottom: "1px solid var(--border)" }}
      >
        <span
          className="text-[10px] font-semibold uppercase tracking-[0.1em]"
          style={{ color: "var(--text-muted)", fontFamily: "'Plus Jakarta Sans', sans-serif" }}
        >
          History
        </span>
        <button
          onClick={onToggle}
          className="p-1.5 rounded-lg transition-colors"
          style={{ color: "var(--text-muted)" }}
          onMouseEnter={e => e.currentTarget.style.background = "var(--bg-raised)"}
          onMouseLeave={e => e.currentTarget.style.background = "transparent"}
        >
          <IconChevron />
        </button>
      </div>

      {/* New Research */}
      <div className="p-3 shrink-0">
        <button
          onClick={onNewResearch}
          className="w-full py-2 rounded-xl text-xs font-semibold text-white flex items-center justify-center gap-2 transition-all duration-200"
          style={{ background: "var(--gradient-primary)" }}
          onMouseEnter={e => e.currentTarget.style.opacity = "0.9"}
          onMouseLeave={e => e.currentTarget.style.opacity = "1"}
        >
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
            <path d="M12 5v14M5 12h14"/>
          </svg>
          New Research
        </button>
      </div>

      {/* List */}
      <div className="flex-1 overflow-y-auto px-2 pb-3">
        {history.length === 0 ? (
          <div className="text-center py-16 px-4">
            <div
              className="w-10 h-10 mx-auto mb-3 rounded-xl flex items-center justify-center"
              style={{ background: "var(--bg-raised)", border: "1px solid var(--border)" }}
            >
              <IconSearch />
            </div>
            <p className="text-xs font-medium" style={{ color: "var(--text-muted)" }}>No research yet</p>
            <p className="text-[11px] mt-1" style={{ color: "var(--text-muted)" }}>Start above to begin</p>
          </div>
        ) : (
          Object.entries(grouped).map(([label, items]) => (
            <div key={label} className="mb-4">
              <p
                className="text-[10px] font-semibold uppercase tracking-[0.08em] px-2 mb-2 pt-1"
                style={{ color: "var(--text-muted)", fontFamily: "'Plus Jakarta Sans', sans-serif" }}
              >
                {label}
              </p>
              <div className="space-y-0.5">
                {items.map((entry) => (
                  <div
                    key={entry.id}
                    onClick={() => onSelect(entry)}
                    onMouseEnter={() => setHoveredId(entry.id)}
                    onMouseLeave={() => setHoveredId(null)}
                    className="group relative flex items-start gap-2.5 px-2.5 py-2.5 rounded-xl cursor-pointer transition-all duration-150"
                    style={{
                      background: activeId === entry.id ? "var(--bg-overlay)" : hoveredId === entry.id ? "var(--bg-raised)" : "transparent",
                      border: activeId === entry.id ? "1px solid var(--border-accent)" : "1px solid transparent",
                    }}
                  >
                    {/* Status */}
                    <div className="mt-1 shrink-0">
                      {entry.status === "running" && (
                        <div className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ background: "var(--warning)" }} />
                      )}
                      {entry.status === "complete" && (
                        <div className="w-1.5 h-1.5 rounded-full" style={{ background: "var(--success)" }} />
                      )}
                      {entry.status === "error" && (
                        <div className="w-1.5 h-1.5 rounded-full" style={{ background: "var(--error)" }} />
                      )}
                    </div>

                    <div className="flex-1 min-w-0 pr-5">
                      <p
                        className="text-xs font-medium leading-snug truncate"
                        style={{ color: activeId === entry.id ? "var(--text-primary)" : "var(--text-secondary)" }}
                      >
                        {entry.topic}
                      </p>
                      <div className="flex items-center gap-2 mt-1">
                        <span className="text-[10px]" style={{ color: "var(--text-muted)" }}>
                          {formatTime(entry.timestamp)}
                        </span>
                        {entry.status === "complete" && entry.results && (
                          <span className="text-[10px]" style={{ color: "var(--accent)" }}>
                            {entry.results.papers?.length || 0} papers
                          </span>
                        )}
                      </div>
                    </div>

                    {hoveredId === entry.id && (
                      <button
                        onClick={(e) => { e.stopPropagation(); onDelete(entry.id); }}
                        className="absolute right-2 top-2.5 p-1 rounded-md transition-all"
                        style={{ color: "var(--text-muted)" }}
                        onMouseEnter={e => { e.currentTarget.style.background = "rgba(255,84,112,0.1)"; e.currentTarget.style.color = "var(--error)"; }}
                        onMouseLeave={e => { e.currentTarget.style.background = "transparent"; e.currentTarget.style.color = "var(--text-muted)"; }}
                      >
                        <IconTrash />
                      </button>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ))
        )}
      </div>

      {/* Footer */}
      <div className="p-3 shrink-0" style={{ borderTop: "1px solid var(--border)" }}>
        <div className="flex items-center gap-2.5 px-1">
          <div
            className="w-6 h-6 rounded-md flex items-center justify-center text-[9px] font-bold text-white shrink-0"
            style={{ background: "var(--gradient-primary)" }}
          >
            RS
          </div>
          <div>
            <p className="text-[11px] font-semibold" style={{ color: "var(--text-secondary)", fontFamily: "'Plus Jakarta Sans', sans-serif" }}>
              ResearchSynth v1.2
            </p>
            <p className="text-[10px]" style={{ color: "var(--text-muted)" }}>7-Agent Pipeline</p>
          </div>
        </div>
      </div>
    </div>
  );
}
