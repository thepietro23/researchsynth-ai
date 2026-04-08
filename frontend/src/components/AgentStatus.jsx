const AGENT_INFO = {
  search:     { name: "Search Agent",      desc: "Finding relevant papers on arXiv",           step: "01" },
  reader:     { name: "Reader Agent",      desc: "Reading and summarizing papers via RAG",      step: "02" },
  analyst:    { name: "Analyst Agent",     desc: "Identifying gaps and key findings",           step: "03" },
  experiment: { name: "Experiment Agent",  desc: "Designing a research experiment",             step: "04" },
  codegen:    { name: "CodeGen Agent",     desc: "Generating Python implementation",            step: "05" },
  writer:     { name: "Writer Agent",      desc: "Composing the research paper draft",          step: "06" },
  critic:     { name: "Critic Agent",      desc: "Reviewing and scoring the draft",             step: "07" },
  revision:   { name: "Revision Loop",     desc: "Improving draft based on critic feedback",    step: "↺" },
};

const ALL_AGENTS = ["search", "reader", "analyst", "experiment", "codegen", "writer", "critic"];

function AgentIcon({ agentKey }) {
  const icons = {
    search:     <><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></>,
    reader:     <><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></>,
    analyst:    <><path d="M2 20h20"/><path d="M5 20V10l7-7 7 7v10"/><path d="M9 20v-5h6v5"/></>,
    experiment: <><path d="M9 3H5a2 2 0 0 0-2 2v4m6-6h10a2 2 0 0 1 2 2v4M9 3v11l3 3 3-3V3"/></>,
    codegen:    <><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></>,
    writer:     <><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></>,
    critic:     <><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></>,
    revision:   <><path d="M23 4v6h-6"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></>,
  };
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
      {icons[agentKey] || icons.search}
    </svg>
  );
}

import { useState, useEffect } from "react";

export default function AgentStatus({ updates, topic, activeAgent }) {
  const [elapsed, setElapsed] = useState(0);

  useEffect(() => {
    const t = setInterval(() => setElapsed(s => s + 1), 1000);
    return () => clearInterval(t);
  }, []);

  const formatElapsed = (s) => {
    if (s < 60) return `${s}s`;
    return `${Math.floor(s / 60)}m ${s % 60}s`;
  };

  const doneAgents = updates.filter((u) => u.status === "done").map((u) => u.agent);
  const progress = Math.round((doneAgents.length / ALL_AGENTS.length) * 100);

  return (
    <div className="max-w-xl mx-auto pt-6 animate-fade-up">

      {/* Header */}
      <div className="text-center mb-10">
        <div
          className="w-12 h-12 mx-auto mb-5 rounded-2xl flex items-center justify-center animate-glow"
          style={{ background: "var(--gradient-primary)" }}
        >
          <div
            className="w-5 h-5 rounded-full border-2 border-white/30 border-t-white animate-spin-slow"
          />
        </div>
        <h2
          style={{
            fontFamily: "'Plus Jakarta Sans', sans-serif",
            color: "var(--text-primary)",
            fontSize: "22px",
            fontWeight: 800,
            letterSpacing: "-0.025em",
            marginBottom: "8px",
          }}
        >
          Researching
        </h2>
        <p className="text-[11px] mb-2" style={{ color: "var(--text-muted)", fontFamily: "'JetBrains Mono', monospace" }}>
          {formatElapsed(elapsed)} elapsed
        </p>
        <p
          style={{
            background: "rgba(91,141,246,0.08)",
            border: "1px solid rgba(91,141,246,0.2)",
            color: "var(--accent)",
            padding: "6px 16px",
            borderRadius: "99px",
            display: "inline-block",
            fontSize: "13.5px",
            fontWeight: 500,
          }}
        >
          "{topic}"
        </p>
      </div>

      {/* Progress Bar */}
      <div className="mb-8">
        <div className="flex justify-between mb-2">
          <span className="text-[11px] font-medium" style={{ color: "var(--text-muted)" }}>Pipeline Progress</span>
          <span className="text-[11px] font-semibold" style={{ color: "var(--text-secondary)" }}>{progress}%</span>
        </div>
        <div
          className="w-full h-1 rounded-full overflow-hidden"
          style={{ background: "var(--bg-overlay)" }}
        >
          <div
            className="h-full rounded-full transition-all duration-700 ease-out"
            style={{ width: `${progress}%`, background: "var(--gradient-primary)" }}
          />
        </div>
      </div>

      {/* Agent Pipeline */}
      <div className="relative">
        {/* Vertical connector line */}
        <div
          className="absolute left-[18px] top-0 bottom-0 w-px"
          style={{ background: "var(--border)" }}
        />

        <div className="space-y-2">
          {ALL_AGENTS.map((agentKey, idx) => {
            const info = AGENT_INFO[agentKey];
            const update = updates.find((u) => u.agent === agentKey);
            const isActive = activeAgent === agentKey;
            const isDone   = doneAgents.includes(agentKey);
            const isError  = update?.status === "error";
            const isWaiting = !update;

            return (
              <div
                key={agentKey}
                className="flex items-center gap-4 transition-all duration-300"
                style={{ opacity: isWaiting ? 0.35 : 1 }}
              >
                {/* Node */}
                <div
                  className="relative z-10 w-9 h-9 rounded-xl shrink-0 flex items-center justify-center text-[10px] font-bold transition-all duration-300"
                  style={
                    isDone  ? { background: "rgba(16,217,160,0.1)", border: "1px solid rgba(16,217,160,0.3)", color: "var(--success)" }
                  : isActive ? { background: "var(--gradient-primary)", border: "none", color: "#fff", boxShadow: "0 0 20px rgba(91,141,246,0.4)" }
                  : isError  ? { background: "rgba(255,84,112,0.1)", border: "1px solid rgba(255,84,112,0.3)", color: "var(--error)" }
                  :             { background: "var(--bg-raised)", border: "1px solid var(--border)", color: "var(--text-muted)" }
                  }
                >
                  {isDone ? (
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                      <path d="M20 6L9 17l-5-5"/>
                    </svg>
                  ) : isActive ? (
                    <div className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin-slow" />
                  ) : isError ? (
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                      <path d="M18 6L6 18M6 6l12 12"/>
                    </svg>
                  ) : (
                    info.step
                  )}
                </div>

                {/* Info */}
                <div
                  className="flex-1 flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200"
                  style={{
                    background: isActive ? "var(--bg-overlay)" : "transparent",
                    border: isActive ? "1px solid var(--border-accent)" : "1px solid transparent",
                  }}
                >
                  <div style={{ color: isActive ? "var(--accent)" : isDone ? "var(--success)" : "var(--text-muted)" }}>
                    <AgentIcon agentKey={agentKey} />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p
                      className="text-[13px] font-semibold leading-none mb-0.5"
                      style={{
                        color: isWaiting ? "var(--text-muted)" : "var(--text-primary)",
                        fontFamily: "'Plus Jakarta Sans', sans-serif",
                      }}
                    >
                      {info.name}
                    </p>
                    <p style={{ color: "var(--text-muted)", fontSize: "12px", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                      {update?.message || info.desc}
                    </p>
                  </div>
                  {isActive && (
                    <div className="shrink-0">
                      <div
                        className="px-2.5 py-1 rounded-full text-[10px] font-semibold animate-pulse-slow"
                        style={{ background: "rgba(91,141,246,0.12)", color: "var(--accent)", fontFamily: "'Plus Jakarta Sans', sans-serif" }}
                      >
                        Running
                      </div>
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
