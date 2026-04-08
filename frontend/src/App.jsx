import { useState, useEffect } from "react";
import Sidebar from "./components/Sidebar";
import TopicInput from "./components/TopicInput";
import AgentStatus from "./components/AgentStatus";
import ResultsDashboard from "./components/ResultsDashboard";
import ExplainPanel from "./components/ExplainPanel";

export default function App() {
  const [stage, setStage] = useState("input"); // input | running | results
  const [topic, setTopic] = useState("");
  const [agentUpdates, setAgentUpdates] = useState([]);
  const [results, setResults] = useState(null);
  const [showExplain, setShowExplain] = useState(false);
  const [activeAgent, setActiveAgent] = useState(null);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  // Research History — stored in memory (persists during session)
  const [history, setHistory] = useState([]);
  const [activeHistoryId, setActiveHistoryId] = useState(null);

  const startResearch = async (researchTopic) => {
    setTopic(researchTopic);
    setStage("running");
    setAgentUpdates([]);
    setResults(null);
    setActiveAgent(null);

    // Create history entry
    const historyId = Date.now().toString();
    const newEntry = {
      id: historyId,
      topic: researchTopic,
      timestamp: new Date().toISOString(),
      status: "running",
      results: null,
    };
    setHistory((prev) => [newEntry, ...prev]);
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
          if (line.startsWith("data: ")) {
            try {
              const data = JSON.parse(line.slice(6));

              if (data.type === "status") {
                setActiveAgent(data.agent);
                setAgentUpdates((prev) => [
                  ...prev,
                  { agent: data.agent, message: data.message, status: "running" },
                ]);
              } else if (data.type === "agent_done") {
                setAgentUpdates((prev) =>
                  prev.map((u) =>
                    u.agent === data.agent ? { ...u, status: "done" } : u
                  )
                );
              } else if (data.type === "complete") {
                setResults(data);
                setStage("results");
                setActiveAgent(null);
                // Update history entry
                setHistory((prev) =>
                  prev.map((h) =>
                    h.id === historyId
                      ? { ...h, status: "complete", results: data }
                      : h
                  )
                );
              } else if (data.type === "error") {
                setAgentUpdates((prev) => [
                  ...prev,
                  { agent: data.agent, message: `Error: ${data.error}`, status: "error" },
                ]);
              }
            } catch (e) {
              // skip
            }
          }
        }
      }
    } catch (error) {
      console.error("Stream error:", error);
      setHistory((prev) =>
        prev.map((h) =>
          h.id === historyId ? { ...h, status: "error" } : h
        )
      );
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
    setHistory((prev) => prev.filter((h) => h.id !== id));
    if (activeHistoryId === id) {
      setStage("input");
      setResults(null);
      setTopic("");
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
    <div className="flex h-screen bg-[#0F172A] text-[#F8FAFC] overflow-hidden"
         style={{ fontFamily: "'Inter', sans-serif" }}>
      {/* Sidebar */}
      <Sidebar
        isOpen={sidebarOpen}
        onToggle={() => setSidebarOpen(!sidebarOpen)}
        history={history}
        activeId={activeHistoryId}
        onSelect={loadHistory}
        onDelete={deleteHistory}
        onNewResearch={newResearch}
      />

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top Bar */}
        <header className="h-16 border-b border-[#1E293B] bg-[#0F172A]/80 backdrop-blur-md flex items-center justify-between px-6 shrink-0">
          <div className="flex items-center gap-3">
            {!sidebarOpen && (
              <button
                onClick={() => setSidebarOpen(true)}
                className="p-2 rounded-xl hover:bg-[#1E293B] transition-colors"
              >
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M3 12h18M3 6h18M3 18h18" />
                </svg>
              </button>
            )}
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-xl flex items-center justify-center text-sm font-bold text-white"
                   style={{ background: "linear-gradient(135deg, #7C3AED, #3B82F6)" }}>
                RS
              </div>
              <div>
                <h1 className="text-sm font-semibold tracking-tight">ResearchSynth AI</h1>
                <p className="text-[11px] text-[#64748B]">Autonomous Research Scientist</p>
              </div>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => setShowExplain(!showExplain)}
              className={`px-4 py-2 text-xs font-medium rounded-xl transition-all duration-200 ${
                showExplain
                  ? "text-white shadow-lg shadow-purple-500/20"
                  : "bg-[#1E293B] text-[#CBD5E1] hover:bg-[#334155]"
              }`}
              style={showExplain ? { background: "linear-gradient(135deg, #7C3AED, #3B82F6)" } : {}}
            >
              {showExplain ? "✦ Explain On" : "✦ Explain Mode"}
            </button>
          </div>
        </header>

        {/* Content Area */}
        <main className="flex-1 overflow-y-auto">
          <div className={`flex h-full ${showExplain ? "gap-0" : ""}`}>
            {/* Main Area */}
            <div className={`${showExplain ? "w-2/3 border-r border-[#1E293B]" : "w-full"} transition-all duration-300 overflow-y-auto p-6`}>
              {stage === "input" && <TopicInput onSubmit={startResearch} />}
              {stage === "running" && (
                <AgentStatus updates={agentUpdates} topic={topic} activeAgent={activeAgent} />
              )}
              {stage === "results" && results && (
                <ResultsDashboard results={results} onReset={newResearch} />
              )}
            </div>

            {/* Explain Panel */}
            {showExplain && (
              <div className="w-1/3 overflow-y-auto p-5 bg-[#0B1220]">
                <ExplainPanel activeAgent={activeAgent} stage={stage} />
              </div>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}