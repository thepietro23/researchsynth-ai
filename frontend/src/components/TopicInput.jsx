import { useState } from "react";

const SUGGESTIONS = [
  "Retrieval Augmented Generation for LLMs",
  "Multi-agent systems with Large Language Models",
  "Prompt engineering techniques and optimization",
  "Vision-Language Models and multimodal AI",
  "AI agents for autonomous code generation",
  "Federated learning with differential privacy",
];

const FEATURES = [
  {
    icon: (
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
        <circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>
      </svg>
    ),
    label: "Paper Discovery",
    desc: "Searches arXiv for the most relevant recent papers on your topic",
    color: "var(--accent)",
    glow: "rgba(91,141,246,0.08)",
  },
  {
    icon: (
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
        <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>
        <path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>
      </svg>
    ),
    label: "Multi-Agent Pipeline",
    desc: "7 specialized agents collaborate — search, analyse, design, code, write, critique",
    color: "var(--accent-purple)",
    glow: "rgba(139,108,247,0.08)",
  },
  {
    icon: (
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
        <polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/>
        <line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/>
      </svg>
    ),
    label: "Full Draft Output",
    desc: "Complete paper with literature review, gaps, experiment design, and Python code",
    color: "var(--success)",
    glow: "rgba(16,217,160,0.08)",
  },
];

export default function TopicInput({ onSubmit }) {
  const [topic, setTopic] = useState("");
  const [loading, setLoading] = useState(false);
  const [focused, setFocused] = useState(false);

  const handleSubmit = () => {
    if (!topic.trim() || loading) return;
    setLoading(true);
    onSubmit(topic.trim());
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-[calc(100vh-120px)] py-12">

      {/* Ambient glow */}
      <div
        className="absolute inset-0 pointer-events-none overflow-hidden"
        style={{ zIndex: 0 }}
      >
        <div
          style={{
            position: "absolute",
            top: "20%",
            left: "50%",
            transform: "translateX(-50%)",
            width: "600px",
            height: "300px",
            background: "radial-gradient(ellipse, rgba(91,141,246,0.08) 0%, transparent 70%)",
            filter: "blur(40px)",
          }}
        />
      </div>

      <div className="relative z-10 w-full max-w-2xl">

        {/* Badge */}
        <div className="flex justify-center mb-8 animate-fade-up">
          <div
            className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full"
            style={{
              background: "rgba(91,141,246,0.08)",
              border: "1px solid rgba(91,141,246,0.2)",
              color: "var(--accent)",
              fontFamily: "'Plus Jakarta Sans', sans-serif",
              fontSize: "11.5px",
              fontWeight: 600,
              letterSpacing: "0.06em",
              textTransform: "uppercase",
            }}
          >
            <div className="w-1.5 h-1.5 rounded-full animate-pulse-slow" style={{ background: "var(--accent)" }} />
            Powered by 7-Agent AI Pipeline
          </div>
        </div>

        {/* Heading */}
        <div className="text-center mb-10 animate-fade-up delay-100">
          <h1
            style={{
              fontFamily: "'Plus Jakarta Sans', sans-serif",
              color: "var(--text-primary)",
              fontSize: "clamp(32px, 5vw, 44px)",
              fontWeight: 800,
              lineHeight: 1.1,
              letterSpacing: "-0.03em",
              marginBottom: "16px",
            }}
          >
            What would you like{" "}
            <span className="text-gradient">to research?</span>
          </h1>
          <p
            style={{
              color: "var(--text-secondary)",
              fontSize: "15.5px",
              lineHeight: 1.72,
              maxWidth: "480px",
              margin: "0 auto",
              fontFamily: "'Inter', sans-serif",
              fontWeight: 400,
            }}
          >
            Enter any AI/ML topic. Our autonomous pipeline finds papers, synthesizes insights,
            designs experiments, and drafts a complete research paper.
          </p>
        </div>

        {/* Search Input */}
        <div className="animate-fade-up delay-200">
          <div
            className="relative rounded-2xl transition-all duration-300"
            style={{
              background: "var(--bg-surface)",
              border: focused
                ? "1px solid var(--border-accent)"
                : "1px solid var(--border-hover)",
              boxShadow: focused
                ? "0 0 0 4px rgba(91,141,246,0.08), 0 8px 32px rgba(0,0,0,0.3)"
                : "0 4px 20px rgba(0,0,0,0.2)",
            }}
          >
            <div className="flex items-center px-4 gap-3">
              <svg
                width="16" height="16" viewBox="0 0 24 24" fill="none"
                stroke="currentColor" strokeWidth="2" className="shrink-0"
                style={{ color: focused ? "var(--accent)" : "var(--text-muted)", transition: "color 0.2s" }}
              >
                <circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>
              </svg>
              <input
                type="text"
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleSubmit()}
                onFocus={() => setFocused(true)}
                onBlur={() => setFocused(false)}
                placeholder="e.g. Retrieval Augmented Generation for LLMs"
                className="flex-1 py-4 bg-transparent outline-none"
                style={{
                  color: "var(--text-primary)",
                  fontFamily: "'Inter', sans-serif",
                  fontSize: "14.5px",
                }}
              />
              <button
                onClick={handleSubmit}
                disabled={!topic.trim() || loading}
                className="shrink-0 flex items-center gap-2 px-5 py-2.5 rounded-xl text-[13px] font-semibold text-white transition-all duration-200"
                style={{
                  background: topic.trim() && !loading ? "var(--gradient-primary)" : "var(--bg-overlay)",
                  color: topic.trim() && !loading ? "#fff" : "var(--text-muted)",
                  fontFamily: "'Plus Jakarta Sans', sans-serif",
                }}
              >
                {loading ? (
                  <>
                    <div
                      className="w-3.5 h-3.5 rounded-full border-2 border-white/30 border-t-white animate-spin-slow"
                    />
                    Starting
                  </>
                ) : (
                  <>
                    Research
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                      <path d="M5 12h14M12 5l7 7-7 7"/>
                    </svg>
                  </>
                )}
              </button>
            </div>
          </div>

          {/* Suggestions */}
          <div className="mt-5">
            <p
              style={{
                color: "var(--text-muted)",
                fontFamily: "'Plus Jakarta Sans', sans-serif",
                fontSize: "11px",
                fontWeight: 600,
                letterSpacing: "0.09em",
                textTransform: "uppercase",
                textAlign: "center",
                marginBottom: "12px",
              }}
            >
              Try a suggestion
            </p>
            <div className="flex flex-wrap gap-2 justify-center">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  onClick={() => setTopic(s)}
                  className="rounded-full transition-all duration-200"
                  style={{
                    padding: "7px 14px",
                    fontSize: "12px",
                    fontWeight: 500,
                    background: "var(--bg-raised)",
                    border: "1px solid var(--border)",
                    color: "var(--text-secondary)",
                  }}
                  onMouseEnter={e => {
                    e.currentTarget.style.borderColor = "var(--border-accent)";
                    e.currentTarget.style.color = "var(--accent)";
                  }}
                  onMouseLeave={e => {
                    e.currentTarget.style.borderColor = "var(--border)";
                    e.currentTarget.style.color = "var(--text-secondary)";
                  }}
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Feature Cards */}
        <div className="grid grid-cols-3 gap-4 mt-14 animate-fade-up delay-300">
          {FEATURES.map((f) => (
            <div
              key={f.label}
              className="p-5 rounded-2xl transition-all duration-200 group"
              style={{
                background: f.glow,
                border: "1px solid var(--border)",
              }}
              onMouseEnter={e => e.currentTarget.style.borderColor = "var(--border-hover)"}
              onMouseLeave={e => e.currentTarget.style.borderColor = "var(--border)"}
            >
              <div
                className="w-8 h-8 rounded-lg flex items-center justify-center mb-4"
                style={{ background: `${f.glow}`, border: `1px solid ${f.color}22`, color: f.color }}
              >
                {f.icon}
              </div>
              <h3
                style={{
                  color: "var(--text-primary)",
                  fontFamily: "'Plus Jakarta Sans', sans-serif",
                  fontSize: "13.5px",
                  fontWeight: 700,
                  marginBottom: "6px",
                  letterSpacing: "-0.01em",
                }}
              >
                {f.label}
              </h3>
              <p style={{ color: "var(--text-muted)", fontSize: "12.5px", lineHeight: 1.65 }}>
                {f.desc}
              </p>
            </div>
          ))}
        </div>

        {/* Stats row */}
        <div
          className="flex items-center justify-center gap-8 mt-10 py-4 animate-fade-up"
          style={{ borderTop: "1px solid var(--border)" }}
        >
          {[
            { value: "7", label: "Specialized Agents" },
            { value: "RAG", label: "Vector Retrieval" },
            { value: "SSE", label: "Real-time Streaming" },
          ].map((s) => (
            <div key={s.label} className="text-center">
              <p
                className="text-gradient"
                style={{ fontFamily: "'Plus Jakarta Sans', sans-serif", fontSize: "14px", fontWeight: 800, letterSpacing: "-0.01em" }}
              >
                {s.value}
              </p>
              <p style={{ color: "var(--text-muted)", fontSize: "11.5px", marginTop: "3px" }}>{s.label}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
