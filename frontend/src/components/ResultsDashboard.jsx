import { useState } from "react";
import ReactMarkdown from "react-markdown";
import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { oneDark } from "react-syntax-highlighter/dist/esm/styles/prism";

const TABS = [
  { id: "papers", label: "Papers", icon: "📄" },
  { id: "summary", label: "Literature Review", icon: "📝" },
  { id: "gaps", label: "Gaps & Findings", icon: "🔍" },
  { id: "experiment", label: "Experiment", icon: "🧪" },
  { id: "code", label: "Code", icon: "💻" },
  { id: "draft", label: "Draft Paper", icon: "✍️" },
  { id: "review", label: "Review", icon: "🎯" },
];

export default function ResultsDashboard({ results }) {
  const [activeTab, setActiveTab] = useState("papers");

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-4">
          <div className="w-8 h-8 rounded-xl flex items-center justify-center"
               style={{ background: "linear-gradient(135deg, #22C55E, #10B981)" }}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5">
              <path d="M20 6L9 17l-5-5" />
            </svg>
          </div>
          <div>
            <h2 className="text-xl font-bold text-[#F8FAFC]">Research Complete</h2>
            <p className="text-xs text-[#7C3AED] font-medium">"{results.topic}"</p>
          </div>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-4 gap-3">
          {[
            { label: "Papers", value: results.papers?.length || 0, color: "#3B82F6" },
            { label: "Gaps Found", value: results.gaps?.length || 0, color: "#EF4444" },
            { label: "Code Lines", value: results.generated_code?.split("\n").length || 0, color: "#F59E0B" },
            { label: "Score", value: `${results.review_score}/10`, color: "#22C55E" },
          ].map((s) => (
            <div key={s.label} className="p-4 rounded-2xl bg-[#1E293B] border border-[#334155]/50">
              <p className="text-2xl font-bold" style={{ color: s.color }}>{s.value}</p>
              <p className="text-[11px] text-[#64748B] font-medium mt-1">{s.label}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 mb-5 overflow-x-auto pb-1 scrollbar-hide">
        {TABS.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`px-4 py-2.5 text-xs font-medium rounded-xl whitespace-nowrap transition-all duration-200 ${
              activeTab === tab.id
                ? "text-white shadow-lg shadow-purple-500/20"
                : "text-[#94A3B8] bg-[#111827] hover:bg-[#1E293B] hover:text-[#CBD5E1]"
            }`}
            style={activeTab === tab.id ? { background: "linear-gradient(135deg, #7C3AED, #3B82F6)" } : {}}
          >
            {tab.icon} {tab.label}
          </button>
        ))}
      </div>

      {/* Content */}
      <div className="bg-[#111827] rounded-2xl border border-[#1E293B] p-6 min-h-[400px]">
        {activeTab === "papers" && <PapersTab papers={results.papers} />}
        {activeTab === "summary" && <MarkdownTab content={results.literature_review} />}
        {activeTab === "gaps" && (
          <GapsTab gaps={results.gaps} findings={results.key_findings} contradictions={results.contradictions} />
        )}
        {activeTab === "experiment" && <MarkdownTab content={results.experiment_plan} />}
        {activeTab === "code" && <CodeTab code={results.generated_code} />}
        {activeTab === "draft" && <MarkdownTab content={results.draft_paper} />}
        {activeTab === "review" && <ReviewTab review={results.review} score={results.review_score} />}
      </div>

      {/* Agent Logs */}
      <div className="mt-5 p-4 rounded-2xl bg-[#0B1220] border border-[#1E293B]">
        <h3 className="text-xs font-semibold text-[#475569] uppercase tracking-wider mb-3">Agent Activity Log</h3>
        <div className="space-y-1.5">
          {results.agent_logs?.map((log, i) => (
            <p key={i} className="text-[11px] text-[#64748B] font-mono">{log}</p>
          ))}
        </div>
      </div>
    </div>
  );
}

function PapersTab({ papers }) {
  if (!papers?.length) return <Empty text="No papers found." />;
  return (
    <div className="space-y-3">
      {papers.map((p, i) => (
        <div key={i} className="p-4 rounded-xl bg-[#0F172A] border border-[#1E293B] hover:border-[#334155] transition-colors">
          <div className="flex items-start justify-between gap-3">
            <div className="flex-1 min-w-0">
              <h3 className="text-sm font-semibold text-[#E2E8F0] leading-snug mb-1.5">{p.title}</h3>
              <p className="text-[11px] text-[#64748B] mb-2">
                {p.authors?.slice(0, 3).join(", ")} • {p.published} • {p.primary_category}
              </p>
              <p className="text-xs text-[#94A3B8] leading-relaxed">{p.abstract?.slice(0, 250)}...</p>
            </div>
            <a
              href={p.pdf_url}
              target="_blank"
              rel="noopener noreferrer"
              className="shrink-0 px-3 py-1.5 text-[11px] font-medium rounded-lg text-[#3B82F6] bg-blue-500/10 border border-blue-500/20 hover:bg-blue-500/20 transition-colors"
            >
              PDF →
            </a>
          </div>
        </div>
      ))}
    </div>
  );
}

function MarkdownTab({ content }) {
  if (!content) return <Empty text="No content generated." />;
  return (
    <div className="prose prose-invert prose-sm max-w-none
                    prose-headings:text-[#E2E8F0] prose-headings:font-semibold
                    prose-p:text-[#CBD5E1] prose-p:leading-relaxed
                    prose-strong:text-[#F8FAFC]
                    prose-li:text-[#CBD5E1]
                    prose-a:text-[#7C3AED]">
      <ReactMarkdown>{content}</ReactMarkdown>
    </div>
  );
}

function GapsTab({ gaps, findings, contradictions }) {
  return (
    <div className="space-y-8">
      <Section
        title="Research Gaps"
        icon="🔍"
        items={gaps}
        color="#EF4444"
        bgColor="rgba(239,68,68,0.05)"
        borderColor="rgba(239,68,68,0.15)"
      />
      <Section
        title="Key Findings"
        icon="📌"
        items={findings}
        color="#22C55E"
        bgColor="rgba(34,197,94,0.05)"
        borderColor="rgba(34,197,94,0.15)"
      />
      <Section
        title="Contradictions"
        icon="⚡"
        items={contradictions}
        color="#F59E0B"
        bgColor="rgba(245,158,11,0.05)"
        borderColor="rgba(245,158,11,0.15)"
      />
    </div>
  );
}

function Section({ title, icon, items, color, bgColor, borderColor }) {
  if (!items?.length) return null;
  return (
    <div>
      <h3 className="text-base font-semibold mb-3 flex items-center gap-2" style={{ color }}>
        <span>{icon}</span> {title}
      </h3>
      <div className="space-y-2">
        {items.map((item, i) => (
          <div
            key={i}
            className="flex gap-3 p-3.5 rounded-xl"
            style={{ background: bgColor, border: `1px solid ${borderColor}` }}
          >
            <span className="text-xs font-bold mt-0.5 shrink-0" style={{ color }}>
              {i + 1}
            </span>
            <p className="text-xs text-[#CBD5E1] leading-relaxed">{item}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

function CodeTab({ code }) {
  if (!code) return <Empty text="No code generated." />;
  const [copied, setCopied] = useState(false);

  const copy = () => {
    navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="relative">
      <button
        onClick={copy}
        className="absolute top-3 right-3 px-3 py-1.5 text-[11px] font-medium rounded-lg bg-[#1E293B] hover:bg-[#334155] text-[#CBD5E1] z-10 transition-colors"
      >
        {copied ? "✓ Copied" : "Copy"}
      </button>
      <SyntaxHighlighter
        language="python"
        style={oneDark}
        customStyle={{
          borderRadius: "16px",
          fontSize: "12px",
          maxHeight: "500px",
          background: "#0F172A",
          border: "1px solid #1E293B",
        }}
        showLineNumbers
      >
        {code}
      </SyntaxHighlighter>
    </div>
  );
}

function ReviewTab({ review, score }) {
  const isGood = score >= 7;
  return (
    <div>
      <div className="flex items-center gap-6 mb-6 p-5 rounded-2xl bg-[#0F172A] border border-[#1E293B]">
        <div
          className="text-5xl font-bold"
          style={{ color: isGood ? "#22C55E" : "#F59E0B" }}
        >
          {score}
        </div>
        <div>
          <p className="text-lg font-semibold text-[#E2E8F0]">/10</p>
          <div
            className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-medium mt-1"
            style={{
              background: isGood ? "rgba(34,197,94,0.1)" : "rgba(245,158,11,0.1)",
              color: isGood ? "#22C55E" : "#F59E0B",
              border: `1px solid ${isGood ? "rgba(34,197,94,0.2)" : "rgba(245,158,11,0.2)"}`,
            }}
          >
            {isGood ? "✅ Accepted" : "🔄 Needs Revision"}
          </div>
        </div>
      </div>
      <div className="p-5 rounded-2xl bg-[#0F172A] border border-[#1E293B]">
        <pre className="text-xs text-[#CBD5E1] whitespace-pre-wrap leading-relaxed font-sans">{review}</pre>
      </div>
    </div>
  );
}

function Empty({ text }) {
  return (
    <div className="flex items-center justify-center h-40 text-sm text-[#475569]">{text}</div>
  );
}