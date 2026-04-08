import { useState } from "react";

export default function Sidebar({ isOpen, onToggle, history, activeId, onSelect, onDelete, onNewResearch }) {
  const [hoveredId, setHoveredId] = useState(null);

  if (!isOpen) return null;

  const formatTime = (iso) => {
    const d = new Date(iso);
    const now = new Date();
    const diff = now - d;
    if (diff < 60000) return "Just now";
    if (diff < 3600000) return `${Math.floor(diff / 60000)}m ago`;
    if (diff < 86400000) return `${Math.floor(diff / 3600000)}h ago`;
    return d.toLocaleDateString("en-US", { month: "short", day: "numeric" });
  };

  const grouped = groupByDate(history);

  return (
    <div className="w-72 h-full bg-[#0B1220] border-r border-[#1E293B] flex flex-col shrink-0">
      {/* Header */}
      <div className="h-16 px-4 flex items-center justify-between border-b border-[#1E293B] shrink-0">
        <span className="text-xs font-semibold text-[#94A3B8] uppercase tracking-wider">Research History</span>
        <button
          onClick={onToggle}
          className="p-1.5 rounded-lg hover:bg-[#1E293B] transition-colors text-[#64748B]"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M11 19l-7-7 7-7M18 19l-7-7 7-7" />
          </svg>
        </button>
      </div>

      {/* New Research Button */}
      <div className="p-3 shrink-0">
        <button
          onClick={onNewResearch}
          className="w-full py-2.5 rounded-xl text-sm font-medium text-white flex items-center justify-center gap-2 transition-all duration-200 hover:shadow-lg hover:shadow-purple-500/20"
          style={{ background: "linear-gradient(135deg, #7C3AED, #3B82F6)" }}
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
            <path d="M12 5v14M5 12h14" />
          </svg>
          New Research
        </button>
      </div>

      {/* History List */}
      <div className="flex-1 overflow-y-auto px-3 pb-3">
        {history.length === 0 ? (
          <div className="text-center py-12">
            <div className="text-3xl mb-3 opacity-50">🔬</div>
            <p className="text-xs text-[#64748B]">No research yet</p>
            <p className="text-[11px] text-[#475569] mt-1">Start your first research above</p>
          </div>
        ) : (
          Object.entries(grouped).map(([label, items]) => (
            <div key={label} className="mb-4">
              <p className="text-[10px] font-semibold text-[#475569] uppercase tracking-wider px-2 mb-1.5">{label}</p>
              <div className="space-y-1">
                {items.map((entry) => (
                  <div
                    key={entry.id}
                    onClick={() => onSelect(entry)}
                    onMouseEnter={() => setHoveredId(entry.id)}
                    onMouseLeave={() => setHoveredId(null)}
                    className={`group relative flex items-start gap-3 p-2.5 rounded-xl cursor-pointer transition-all duration-200 ${
                      activeId === entry.id
                        ? "bg-[#1E293B] border border-[#7C3AED]/30"
                        : "hover:bg-[#111827] border border-transparent"
                    }`}
                  >
                    {/* Status Dot */}
                    <div className="mt-1.5 shrink-0">
                      {entry.status === "running" && (
                        <div className="w-2 h-2 rounded-full bg-yellow-400 animate-pulse" />
                      )}
                      {entry.status === "complete" && (
                        <div className="w-2 h-2 rounded-full bg-emerald-400" />
                      )}
                      {entry.status === "error" && (
                        <div className="w-2 h-2 rounded-full bg-red-400" />
                      )}
                    </div>

                    {/* Content */}
                    <div className="flex-1 min-w-0">
                      <p className="text-xs font-medium text-[#E2E8F0] truncate leading-tight">
                        {entry.topic}
                      </p>
                      <div className="flex items-center gap-2 mt-1">
                        <span className="text-[10px] text-[#64748B]">{formatTime(entry.timestamp)}</span>
                        {entry.status === "complete" && entry.results && (
                          <span className="text-[10px] text-[#7C3AED]">
                            {entry.results.papers?.length || 0} papers
                          </span>
                        )}
                      </div>
                    </div>

                    {/* Delete Button */}
                    {hoveredId === entry.id && (
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          onDelete(entry.id);
                        }}
                        className="absolute right-2 top-2 p-1 rounded-lg bg-[#1E293B] hover:bg-red-500/20 hover:text-red-400 text-[#64748B] transition-colors"
                      >
                        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                          <path d="M18 6L6 18M6 6l12 12" />
                        </svg>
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
      <div className="p-3 border-t border-[#1E293B] shrink-0">
        <div className="flex items-center gap-2 px-2">
          <div className="w-6 h-6 rounded-lg flex items-center justify-center text-[10px] font-bold"
               style={{ background: "linear-gradient(135deg, #7C3AED, #3B82F6)" }}>
            AI
          </div>
          <div>
            <p className="text-[11px] font-medium text-[#CBD5E1]">ResearchSynth v1.0</p>
            <p className="text-[10px] text-[#475569]">Multi-Agent Research System</p>
          </div>
        </div>
      </div>
    </div>
  );
}

function groupByDate(items) {
  const now = new Date();
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const yesterday = new Date(today - 86400000);

  const groups = { Today: [], Yesterday: [], Earlier: [] };

  items.forEach((item) => {
    const d = new Date(item.timestamp);
    if (d >= today) groups["Today"].push(item);
    else if (d >= yesterday) groups["Yesterday"].push(item);
    else groups["Earlier"].push(item);
  });

  // Remove empty groups
  return Object.fromEntries(Object.entries(groups).filter(([, v]) => v.length > 0));
}