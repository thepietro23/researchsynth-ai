import { useState, useEffect, useCallback } from "react";
import Sidebar from "./components/Sidebar";
import TopicInput from "./components/TopicInput";
import AgentStatus from "./components/AgentStatus";
import ResultsDashboard from "./components/ResultsDashboard";
import ExplainPanel from "./components/ExplainPanel";

/* ── Theme Toggle Icons ──────────────────────────────────────── */
function SunIcon() {
  return (
    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="4"/>
      <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/>
    </svg>
  );
}
function MoonIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
    </svg>
  );
}

/* ── Theme Toggle Button ─────────────────────────────────────── */
function ThemeToggle({ isDark, onToggle }) {
  return (
    <button
      onClick={onToggle}
      aria-label="Toggle theme"
      className="surface-transition"
      style={{
        display: "flex",
        alignItems: "center",
        gap: "6px",
        padding: "6px 12px",
        borderRadius: "99px",
        fontSize: "12px",
        fontWeight: 600,
        fontFamily: "'Plus Jakarta Sans', sans-serif",
        background: isDark ? "var(--bg-raised)" : "var(--bg-raised)",
        border: "1px solid var(--border-hover)",
        color: "var(--text-secondary)",
        cursor: "pointer",
        transition: "all 0.2s ease",
        whiteSpace: "nowrap",
      }}
      onMouseEnter={e => {
        e.currentTarget.style.borderColor = "var(--border-accent)";
        e.currentTarget.style.color = "var(--accent)";
      }}
      onMouseLeave={e => {
        e.currentTarget.style.borderColor = "var(--border-hover)";
        e.currentTarget.style.color = "var(--text-secondary)";
      }}
    >
      {/* Pill track */}
      <span
        style={{
          display: "inline-flex",
          width: "32px",
          height: "17px",
          borderRadius: "99px",
          background: isDark ? "var(--bg-overlay)" : "var(--gradient-primary)",
          position: "relative",
          flexShrink: 0,
          transition: "background 0.3s ease",
          border: "1px solid var(--border-hover)",
        }}
      >
        {/* Thumb */}
        <span
          style={{
            position: "absolute",
            top: "2px",
            left: isDark ? "2px" : "15px",
            width: "11px",
            height: "11px",
            borderRadius: "50%",
            background: isDark ? "var(--text-muted)" : "#fff",
            transition: "left 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), background 0.25s ease",
            boxShadow: isDark ? "none" : "0 1px 4px rgba(0,0,0,0.2)",
          }}
        />
      </span>
      {isDark ? <><MoonIcon /> Dark</> : <><SunIcon /> Light</>}
    </button>
  );
}

/* ── App ─────────────────────────────────────────────────────── */
export default function App() {
  const [stage, setStage] = useState("input");
  const [topic, setTopic] = useState("");
  const [agentUpdates, setAgentUpdates] = useState([]);
  const [results, setResults] = useState(null);
  const [showExplain, setShowExplain] = useState(false);
  const [activeAgent, setActiveAgent] = useState(null);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [history, setHistory] = useState(() => {
    try {
      const saved = localStorage.getItem("rsai-history");
      return saved ? JSON.parse(saved) : [];
    } catch {
      return [];
    }
  });
  const [activeHistoryId, setActiveHistoryId] = useState(null);

  // ── Theme ─────────────────────────────────────────────────────
  const [isDark, setIsDark] = useState(() => {
    const saved = localStorage.getItem("rsai-theme");
    if (saved) return saved === "dark";
    return window.matchMedia("(prefers-color-scheme: dark)").matches;
  });

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", isDark ? "dark" : "light");
    localStorage.setItem("rsai-theme", isDark ? "dark" : "light");
  }, [isDark]);

  // Persist history (store only completed entries with results to avoid bloat)
  useEffect(() => {
    try {
      const toSave = history.map(h => ({
        id: h.id,
        topic: h.topic,
        timestamp: h.timestamp,
        status: h.status,
        // Only persist results for completed entries; keep last 20
        results: h.status === "complete" ? h.results : null,
      })).slice(0, 20);
      localStorage.setItem("rsai-history", JSON.stringify(toSave));
    } catch {
      // localStorage might be full — fail silently
    }
  }, [history]);

  const toggleTheme = useCallback(() => setIsDark(d => !d), []);

  // ── Research pipeline ─────────────────────────────────────────
  const startResearch = async (researchTopic) => {
    setTopic(researchTopic);
    setStage("running");
    setAgentUpdates([]);
    setResults(null);
    setActiveAgent(null);

    const historyId = Date.now().toString();
    setHistory(prev => [
      { id: historyId, topic: researchTopic, timestamp: new Date().toISOString(), status: "running", results: null },
      ...prev,
    ]);
    setActiveHistoryId(historyId);

    try {
      const response = await fetch("/api/research/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic: researchTopic }),
      });

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() || "";

        for (const line of lines) {
          if (!line.startsWith("data: ")) continue;
          try {
            const data = JSON.parse(line.slice(6));
            if (data.type === "status") {
              setActiveAgent(data.agent);
              setAgentUpdates(prev => [...prev, { agent: data.agent, message: data.message, status: "running" }]);
            } else if (data.type === "agent_done") {
              setAgentUpdates(prev => prev.map(u => u.agent === data.agent ? { ...u, status: "done" } : u));
            } else if (data.type === "complete") {
              setResults(data);
              setStage("results");
              setActiveAgent(null);
              setHistory(prev => prev.map(h => h.id === historyId ? { ...h, status: "complete", results: data } : h));
            } else if (data.type === "error") {
              setAgentUpdates(prev => [...prev, { agent: data.agent, message: `Error: ${data.error}`, status: "error" }]);
            }
          } catch {}
        }
      }
    } catch (err) {
      console.error("Stream error:", err);
      setHistory(prev => prev.map(h => h.id === activeHistoryId ? { ...h, status: "error" } : h));
    }
  };

  const loadHistory = (entry) => {
    if (entry.status === "complete" && entry.results) {
      setTopic(entry.topic);
      setResults(entry.results);
      setStage("results");
      setActiveHistoryId(entry.id);
      setAgentUpdates([]);
    }
  };

  const deleteHistory = (id) => {
    setHistory(prev => prev.filter(h => h.id !== id));
    if (activeHistoryId === id) {
      setStage("input");
      setResults(null);
      setTopic("");
      setActiveHistoryId(null);
    }
  };

  const newResearch = () => {
    setStage("input");
    setTopic("");
    setAgentUpdates([]);
    setResults(null);
    setActiveAgent(null);
    setActiveHistoryId(null);
    setShowExplain(false);
  };

  return (
    <div
      className="flex h-screen overflow-hidden surface-transition"
      style={{ background: "var(--bg-base)", color: "var(--text-primary)", fontFamily: "'Inter', sans-serif" }}
    >
      <Sidebar
        isOpen={sidebarOpen}
        onToggle={() => setSidebarOpen(!sidebarOpen)}
        history={history}
        activeId={activeHistoryId}
        onSelect={loadHistory}
        onDelete={deleteHistory}
        onNewResearch={newResearch}
      />

      <div className="flex-1 flex flex-col overflow-hidden min-w-0">

        {/* ── Top Bar ──────────────────────────────────────────── */}
        <header
          className="h-[60px] shrink-0 flex items-center justify-between px-5 surface-transition"
          style={{
            background: "var(--header-bg)",
            backdropFilter: "blur(24px)",
            WebkitBackdropFilter: "blur(24px)",
            borderBottom: "1px solid var(--border)",
          }}
        >
          {/* Left — logo + sidebar toggle */}
          <div className="flex items-center gap-3">
            {!sidebarOpen && (
              <button
                onClick={() => setSidebarOpen(true)}
                className="p-1.5 rounded-lg surface-transition"
                style={{ color: "var(--text-muted)" }}
                onMouseEnter={e => e.currentTarget.style.background = "var(--bg-raised)"}
                onMouseLeave={e => e.currentTarget.style.background = "transparent"}
              >
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
                  <rect x="3" y="3" width="18" height="18" rx="3"/>
                  <path d="M9 3v18"/>
                </svg>
              </button>
            )}

            <div className="flex items-center gap-2.5">
              <div
                className="w-7 h-7 rounded-lg flex items-center justify-center text-[11px] font-bold text-white shrink-0"
                style={{ background: "var(--gradient-primary)" }}
              >
                RS
              </div>
              <div>
                <p
                  className="text-[13.5px] font-bold tracking-[-0.02em] leading-none mb-0.5"
                  style={{ fontFamily: "'Plus Jakarta Sans', sans-serif", color: "var(--text-primary)" }}
                >
                  ResearchSynth AI
                </p>
                <p
                  className="text-[11px] leading-none"
                  style={{ color: "var(--text-muted)", fontFamily: "'Inter', sans-serif" }}
                >
                  Autonomous Research Scientist
                </p>
              </div>
            </div>
          </div>

          {/* Right — actions */}
          <div className="flex items-center gap-2">
            {stage === "results" && (
              <button
                onClick={newResearch}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[12px] font-medium surface-transition"
                style={{
                  background: "var(--bg-raised)",
                  border: "1px solid var(--border)",
                  color: "var(--text-secondary)",
                  fontFamily: "'Plus Jakarta Sans', sans-serif",
                }}
                onMouseEnter={e => { e.currentTarget.style.borderColor = "var(--border-hover)"; e.currentTarget.style.color = "var(--text-primary)"; }}
                onMouseLeave={e => { e.currentTarget.style.borderColor = "var(--border)"; e.currentTarget.style.color = "var(--text-secondary)"; }}
              >
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                  <path d="M12 5v14M5 12h14"/>
                </svg>
                New
              </button>
            )}

            {/* Explain toggle */}
            <button
              onClick={() => setShowExplain(!showExplain)}
              className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg text-[12px] font-semibold surface-transition"
              style={
                showExplain
                  ? { background: "var(--gradient-primary)", color: "#fff", fontFamily: "'Plus Jakarta Sans', sans-serif" }
                  : { background: "var(--bg-raised)", border: "1px solid var(--border)", color: "var(--text-secondary)", fontFamily: "'Plus Jakarta Sans', sans-serif" }
              }
            >
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="12" cy="12" r="10"/>
                <path d="M12 16v-4M12 8h.01"/>
              </svg>
              {showExplain ? "Explain On" : "Explain"}
            </button>

            {/* Divider */}
            <div style={{ width: "1px", height: "20px", background: "var(--border)", margin: "0 2px" }} />

            {/* Theme toggle */}
            <ThemeToggle isDark={isDark} onToggle={toggleTheme} />
          </div>
        </header>

        {/* ── Content ──────────────────────────────────────────── */}
        <main className="flex-1 overflow-hidden flex">
          <div
            className={`${showExplain ? "flex-1" : "w-full"} overflow-y-auto transition-all duration-300`}
            style={{ borderRight: showExplain ? "1px solid var(--border)" : "none" }}
          >
            <div className="p-6 md:p-10 max-w-4xl mx-auto">
              {stage === "input"   && <TopicInput onSubmit={startResearch} />}
              {stage === "running" && <AgentStatus updates={agentUpdates} topic={topic} activeAgent={activeAgent} />}
              {stage === "results" && results && <ResultsDashboard results={results} onReset={newResearch} />}
            </div>
          </div>

          {showExplain && (
            <div
              className="w-[320px] shrink-0 overflow-y-auto p-5 surface-transition"
              style={{ background: "var(--bg-surface)" }}
            >
              <ExplainPanel activeAgent={activeAgent} stage={stage} />
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
