const AGENT_INFO = {
  search: { icon: "🔍", name: "Search Agent", desc: "Finding relevant papers on arXiv" },
  reader: { icon: "📖", name: "Reader Agent", desc: "Reading and summarizing papers" },
  analyst: { icon: "🔬", name: "Analyst Agent", desc: "Analyzing gaps and findings" },
  experiment: { icon: "🧪", name: "Experiment Agent", desc: "Designing research experiment" },
  codegen: { icon: "💻", name: "CodeGen Agent", desc: "Generating Python implementation" },
  writer: { icon: "✍️", name: "Writer Agent", desc: "Writing research paper draft" },
  critic: { icon: "🎯", name: "Critic Agent", desc: "Reviewing and scoring the draft" },
  revision: { icon: "🔄", name: "Revision Loop", desc: "Improving based on feedback" },
};

const ALL_AGENTS = ["search", "reader", "analyst", "experiment", "codegen", "writer", "critic"];

export default function AgentStatus({ updates, topic, activeAgent }) {
  const doneAgents = updates.filter((u) => u.status === "done").map((u) => u.agent);
  const doneCount = doneAgents.length;
  const progress = Math.round((doneCount / ALL_AGENTS.length) * 100);

  return (
    <div className="max-w-2xl mx-auto pt-8">
      {/* Topic */}
      <div className="text-center mb-10">
        <div className="w-12 h-12 mx-auto mb-4 rounded-2xl flex items-center justify-center shadow-lg shadow-purple-500/20"
             style={{ background: "linear-gradient(135deg, #7C3AED, #3B82F6)" }}>
          <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
        </div>
        <h2 className="text-2xl font-bold mb-2 text-[#F8FAFC]">Researching</h2>
        <p className="text-sm text-[#7C3AED] font-medium">"{topic}"</p>
      </div>

      {/* Progress */}
      <div className="mb-8 px-1">
        <div className="flex justify-between text-xs text-[#64748B] mb-2.5">
          <span className="font-medium">Pipeline Progress</span>
          <span className="font-semibold text-[#CBD5E1]">{progress}%</span>
        </div>
        <div className="w-full h-1.5 bg-[#1E293B] rounded-full overflow-hidden">
          <div
            className="h-full rounded-full transition-all duration-700 ease-out"
            style={{
              width: `${progress}%`,
              background: "linear-gradient(90deg, #7C3AED, #3B82F6)",
            }}
          />
        </div>
      </div>

      {/* Agent Pipeline */}
      <div className="space-y-2.5">
        {ALL_AGENTS.map((agentKey, idx) => {
          const info = AGENT_INFO[agentKey];
          const update = updates.find((u) => u.agent === agentKey);
          const isActive = activeAgent === agentKey;
          const isDone = doneAgents.includes(agentKey);
          const isWaiting = !update;
          const isError = update?.status === "error";

          return (
            <div
              key={agentKey}
              className={`flex items-center gap-4 p-4 rounded-2xl border transition-all duration-300 ${
                isActive
                  ? "bg-[#1E293B] border-[#7C3AED]/40 shadow-lg shadow-purple-500/5"
                  : isDone
                  ? "bg-[#111827] border-[#1E293B]"
                  : isError
                  ? "bg-red-950/20 border-red-800/30"
                  : "bg-[#0F172A] border-[#1E293B]/50 opacity-40"
              }`}
            >
              {/* Number */}
              <div
                className={`w-8 h-8 rounded-xl flex items-center justify-center text-xs font-bold shrink-0 ${
                  isDone
                    ? "bg-emerald-500/20 text-emerald-400"
                    : isActive
                    ? "text-white"
                    : "bg-[#1E293B] text-[#64748B]"
                }`}
                style={isActive ? { background: "linear-gradient(135deg, #7C3AED, #3B82F6)" } : {}}
              >
                {isDone ? "✓" : idx + 1}
              </div>

              {/* Icon + Info */}
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <span className="text-base">{info.icon}</span>
                  <p className={`text-sm font-medium ${isWaiting ? "text-[#475569]" : "text-[#E2E8F0]"}`}>
                    {info.name}
                  </p>
                </div>
                <p className="text-xs text-[#64748B] mt-0.5 truncate">
                  {update?.message || info.desc}
                </p>
              </div>

              {/* Status */}
              <div className="shrink-0">
                {isActive && (
                  <div className="w-5 h-5 border-2 border-[#7C3AED] border-t-transparent rounded-full animate-spin" />
                )}
                {isDone && (
                  <div className="w-5 h-5 rounded-full bg-emerald-500/20 flex items-center justify-center">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#22C55E" strokeWidth="3">
                      <path d="M20 6L9 17l-5-5" />
                    </svg>
                  </div>
                )}
                {isError && (
                  <div className="w-5 h-5 rounded-full bg-red-500/20 flex items-center justify-center">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#EF4444" strokeWidth="3">
                      <path d="M18 6L6 18M6 6l12 12" />
                    </svg>
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}