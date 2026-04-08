import { useState } from "react";

const SUGGESTIONS = [
  "Retrieval Augmented Generation for LLMs",
  "Multi-agent systems using Large Language Models",
  "Prompt engineering techniques and optimization",
  "Vision-Language Models and multimodal AI",
  "AI agents for autonomous code generation",
  "Federated learning with differential privacy",
];

export default function TopicInput({ onSubmit }) {
  const [topic, setTopic] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = () => {
    if (!topic.trim()) return;
    setLoading(true);
    onSubmit(topic.trim());
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-[80vh]">
      {/* Hero */}
      <div className="text-center mb-10">
        <div className="w-16 h-16 mx-auto mb-6 rounded-2xl flex items-center justify-center shadow-lg shadow-purple-500/20"
             style={{ background: "linear-gradient(135deg, #7C3AED, #3B82F6)" }}>
          <span className="text-3xl">🔬</span>
        </div>
        <h2 className="text-[32px] font-bold mb-3 leading-tight"
            style={{ background: "linear-gradient(90deg, #7C3AED, #3B82F6)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>
          What would you like to research?
        </h2>
        <p className="text-[#94A3B8] text-base max-w-xl mx-auto leading-relaxed">
          Enter any AI/ML research topic. Our multi-agent system will find papers,
          analyze them, identify gaps, design experiments, and generate a complete
          research draft.
        </p>
      </div>

      {/* Input */}
      <div className="w-full max-w-2xl">
        <div className="relative group">
          <div className="absolute -inset-0.5 rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-300 blur-sm"
               style={{ background: "linear-gradient(135deg, #7C3AED, #3B82F6)" }} />
          <div className="relative">
            <input
              type="text"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleSubmit()}
              placeholder="e.g., Retrieval Augmented Generation for LLMs"
              className="w-full px-5 py-4 bg-[#1E293B] border border-[#334155] rounded-2xl text-base
                         placeholder-[#64748B] focus:outline-none focus:border-[#7C3AED]
                         transition-all duration-200"
            />
            <button
              onClick={handleSubmit}
              disabled={!topic.trim() || loading}
              className="absolute right-2 top-1/2 -translate-y-1/2 px-5 py-2.5 rounded-xl
                         text-white text-sm font-medium
                         hover:shadow-lg hover:shadow-purple-500/25 transition-all duration-200
                         disabled:opacity-40 disabled:cursor-not-allowed"
              style={{ background: "linear-gradient(135deg, #7C3AED, #3B82F6)" }}
            >
              {loading ? (
                <span className="flex items-center gap-2">
                  <div className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  Starting
                </span>
              ) : (
                "Start Research →"
              )}
            </button>
          </div>
        </div>

        {/* Suggestions */}
        <div className="mt-8">
          <p className="text-xs font-semibold text-[#475569] uppercase tracking-wider mb-3">Suggested Topics</p>
          <div className="flex flex-wrap gap-2">
            {SUGGESTIONS.map((s) => (
              <button
                key={s}
                onClick={() => setTopic(s)}
                className="px-3.5 py-2 text-xs rounded-xl bg-[#1E293B] border border-[#334155]
                           text-[#CBD5E1] hover:border-[#7C3AED]/50 hover:text-[#A78BFA]
                           transition-all duration-200"
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Features */}
      <div className="grid grid-cols-3 gap-5 mt-16 max-w-3xl w-full">
        {[
          {
            icon: "🔍",
            title: "Paper Discovery",
            desc: "Searches arXiv for relevant research papers automatically",
            gradient: "from-blue-500/10 to-cyan-500/10",
            border: "border-blue-500/20",
          },
          {
            icon: "🧠",
            title: "Multi-Agent Analysis",
            desc: "6 specialized AI agents collaborate on your research",
            gradient: "from-purple-500/10 to-pink-500/10",
            border: "border-purple-500/20",
          },
          {
            icon: "📝",
            title: "Draft Generation",
            desc: "Complete research paper with citations and code",
            gradient: "from-emerald-500/10 to-teal-500/10",
            border: "border-emerald-500/20",
          },
        ].map((f) => (
          <div
            key={f.title}
            className={`text-center p-5 rounded-2xl bg-gradient-to-br ${f.gradient} border ${f.border} transition-all duration-200 hover:scale-[1.02]`}
          >
            <div className="text-2xl mb-3">{f.icon}</div>
            <h3 className="font-semibold text-sm mb-1 text-[#E2E8F0]">{f.title}</h3>
            <p className="text-xs text-[#94A3B8] leading-relaxed">{f.desc}</p>
          </div>
        ))}
      </div>
    </div>
  );
}