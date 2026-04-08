import { useState } from "react";
import ReactMarkdown from "react-markdown";
import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { oneDark } from "react-syntax-highlighter/dist/esm/styles/prism";

const TABS = [
  { id: "papers",     label: "Papers",           icon: <TabIconPapers /> },
  { id: "summary",    label: "Literature",        icon: <TabIconDoc /> },
  { id: "gaps",       label: "Gaps & Findings",   icon: <TabIconSearch /> },
  { id: "experiment", label: "Experiment",         icon: <TabIconFlask /> },
  { id: "code",       label: "Code",               icon: <TabIconCode /> },
  { id: "draft",      label: "Draft Paper",        icon: <TabIconPen /> },
  { id: "review",     label: "Review",             icon: <TabIconStar /> },
];

function TabIconPapers() { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>; }
function TabIconDoc()    { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>; }
function TabIconSearch() { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>; }
function TabIconFlask()  { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M9 3H5a2 2 0 0 0-2 2v4m6-6h10a2 2 0 0 1 2 2v4M9 3v11l3 3 3-3V3"/></svg>; }
function TabIconCode()   { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>; }
function TabIconPen()    { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg>; }
function TabIconStar()   { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>; }

export default function ResultsDashboard({ results, onReset }) {
  const [activeTab, setActiveTab] = useState("papers");

  const stats = [
    { label: "Papers", value: results.papers?.length || 0, color: "var(--accent)", bg: "rgba(91,141,246,0.08)" },
    { label: "Gaps Found", value: results.gaps?.length || 0, color: "var(--error)", bg: "rgba(255,84,112,0.08)" },
    { label: "Code Lines", value: results.generated_code?.split("\n").length || 0, color: "var(--warning)", bg: "rgba(251,191,36,0.08)" },
    { label: "Quality Score", value: `${results.review_score}/10`, color: "var(--success)", bg: "rgba(16,217,160,0.08)" },
  ];

  return (
    <div className="animate-fade-up">

      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <div className="flex items-center gap-2.5 mb-1">
            <div
              className="w-6 h-6 rounded-lg flex items-center justify-center"
              style={{ background: "rgba(16,217,160,0.1)", border: "1px solid rgba(16,217,160,0.25)" }}
            >
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="var(--success)" strokeWidth="2.5">
                <path d="M20 6L9 17l-5-5"/>
              </svg>
            </div>
            <h2
              style={{
                fontFamily: "'Plus Jakarta Sans', sans-serif",
                color: "var(--text-primary)",
                fontSize: "19px",
                fontWeight: 800,
                letterSpacing: "-0.025em",
              }}
            >
              Research Complete
            </h2>
          </div>
          <p className="text-[12px] ml-8.5" style={{ color: "var(--text-muted)" }}>
            "{results.topic}"
          </p>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-4 gap-3 mb-6">
        {stats.map((s) => (
          <div
            key={s.label}
            className="p-4 rounded-xl"
            style={{ background: s.bg, border: "1px solid var(--border)" }}
          >
            <p
              style={{
                color: s.color,
                fontFamily: "'Plus Jakarta Sans', sans-serif",
                fontSize: "24px",
                fontWeight: 800,
                letterSpacing: "-0.03em",
                lineHeight: 1,
                marginBottom: "5px",
              }}
            >
              {s.value}
            </p>
            <p style={{ color: "var(--text-muted)", fontSize: "11px", fontWeight: 600, letterSpacing: "0.06em", textTransform: "uppercase" }}>
              {s.label}
            </p>
          </div>
        ))}
      </div>

      {/* Tabs */}
      <div
        className="flex gap-0.5 mb-4 p-1 rounded-xl overflow-x-auto scrollbar-hide"
        style={{ background: "var(--bg-surface)", border: "1px solid var(--border)" }}
      >
        {TABS.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className="flex items-center gap-1.5 whitespace-nowrap transition-all duration-150"
            style={
              activeTab === tab.id
                ? { padding: "7px 13px", borderRadius: "10px", fontSize: "12.5px", fontWeight: 500, background: "var(--bg-overlay)", color: "var(--text-primary)", border: "1px solid var(--border-hover)" }
                : { padding: "7px 13px", borderRadius: "10px", fontSize: "12.5px", fontWeight: 500, color: "var(--text-muted)", border: "1px solid transparent" }
            }
          >
            <span style={{ color: activeTab === tab.id ? "var(--accent)" : "inherit" }}>{tab.icon}</span>
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div
        className="rounded-2xl p-6 min-h-[420px]"
        style={{ background: "var(--bg-surface)", border: "1px solid var(--border)" }}
      >
        {activeTab === "papers"     && <PapersTab papers={results.papers} />}
        {activeTab === "summary"    && <MarkdownTab content={results.literature_review} />}
        {activeTab === "gaps"       && <GapsTab gaps={results.gaps} findings={results.key_findings} contradictions={results.contradictions} />}
        {activeTab === "experiment" && <MarkdownTab content={results.experiment_plan} />}
        {activeTab === "code"       && <CodeTab code={results.generated_code} />}
        {activeTab === "draft"      && <MarkdownTab content={results.draft_paper} />}
        {activeTab === "review"     && <ReviewTab review={results.review} score={results.review_score} />}
      </div>

      {/* Agent Log */}
      {results.agent_logs?.length > 0 && (
        <div
          className="mt-4 p-4 rounded-xl"
          style={{ background: "var(--bg-surface)", border: "1px solid var(--border)" }}
        >
          <p
            className="text-[10px] font-semibold uppercase tracking-[0.08em] mb-3"
            style={{ color: "var(--text-muted)", fontFamily: "'Plus Jakarta Sans', sans-serif" }}
          >
            Agent Activity Log
          </p>
          <div className="space-y-1 max-h-40 overflow-y-auto">
            {results.agent_logs.map((log, i) => (
              <p key={i} className="text-[11px] leading-relaxed" style={{ color: "var(--text-muted)", fontFamily: "'JetBrains Mono', monospace" }}>
                {log}
              </p>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

/* ─── Tabs ─────────────────────────────────────────────────── */

function PapersTab({ papers }) {
  if (!papers?.length) return <Empty text="No papers found." />;
  return (
    <div className="space-y-3">
      {papers.map((p, i) => (
        <div
          key={i}
          className="p-4 rounded-xl transition-all duration-150 group"
          style={{ background: "var(--bg-raised)", border: "1px solid var(--border)" }}
          onMouseEnter={e => e.currentTarget.style.borderColor = "var(--border-hover)"}
          onMouseLeave={e => e.currentTarget.style.borderColor = "var(--border)"}
        >
          <div className="flex items-start justify-between gap-3">
            <div className="flex-1 min-w-0">
              <h3
                style={{
                  color: "var(--text-primary)",
                  fontFamily: "'Plus Jakarta Sans', sans-serif",
                  fontSize: "14px",
                  fontWeight: 700,
                  lineHeight: 1.4,
                  marginBottom: "6px",
                  letterSpacing: "-0.01em",
                }}
              >
                {p.title}
              </h3>
              <p style={{ color: "var(--text-muted)", fontSize: "12px", marginBottom: "8px" }}>
                {p.authors?.slice(0, 3).join(", ")} · {p.published?.slice(0, 4)} · {p.primary_category}
              </p>
              <p style={{ color: "var(--text-secondary)", fontSize: "13px", lineHeight: 1.7 }}>
                {p.abstract?.slice(0, 240)}…
              </p>
            </div>
            {p.pdf_url && (
              <a
                href={p.pdf_url}
                target="_blank"
                rel="noopener noreferrer"
                className="shrink-0 flex items-center gap-1 px-3 py-1.5 rounded-lg text-[11px] font-medium transition-all duration-150"
                style={{
                  background: "rgba(91,141,246,0.08)",
                  border: "1px solid rgba(91,141,246,0.2)",
                  color: "var(--accent)",
                }}
                onMouseEnter={e => e.currentTarget.style.background = "rgba(91,141,246,0.16)"}
                onMouseLeave={e => e.currentTarget.style.background = "rgba(91,141,246,0.08)"}
              >
                PDF
                <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                  <path d="M7 17L17 7M17 7H7M17 7v10"/>
                </svg>
              </a>
            )}
          </div>
        </div>
      ))}
    </div>
  );
}

function MarkdownTab({ content }) {
  if (!content) return <Empty text="No content generated." />;
  return (
    <div className="prose-dark">
      <ReactMarkdown>{content}</ReactMarkdown>
    </div>
  );
}

function GapsTab({ gaps, findings, contradictions }) {
  const sections = [
    { title: "Research Gaps",    items: gaps,          color: "var(--error)",   bg: "rgba(255,84,112,0.06)",   border: "rgba(255,84,112,0.15)" },
    { title: "Key Findings",     items: findings,      color: "var(--success)", bg: "rgba(16,217,160,0.06)",   border: "rgba(16,217,160,0.15)" },
    { title: "Contradictions",   items: contradictions,color: "var(--warning)", bg: "rgba(251,191,36,0.06)",   border: "rgba(251,191,36,0.15)" },
  ];
  return (
    <div className="space-y-8">
      {sections.map(({ title, items, color, bg, border }) =>
        items?.length ? (
          <div key={title}>
            <h3
              className="text-[13px] font-semibold mb-3"
              style={{ color, fontFamily: "'Plus Jakarta Sans', sans-serif" }}
            >
              {title}
            </h3>
            <div className="space-y-2">
              {items.map((item, i) => (
                <div
                  key={i}
                  className="flex gap-3 p-3.5 rounded-xl"
                  style={{ background: bg, border: `1px solid ${border}` }}
                >
                  <span
                    className="text-[10px] font-bold mt-0.5 shrink-0 w-4 text-center"
                    style={{ color }}
                  >
                    {i + 1}
                  </span>
                  <p className="text-[12px] leading-relaxed" style={{ color: "var(--text-secondary)" }}>{item}</p>
                </div>
              ))}
            </div>
          </div>
        ) : null
      )}
    </div>
  );
}

function CodeTab({ code }) {
  const [copied, setCopied] = useState(false);
  if (!code) return <Empty text="No code generated." />;

  const copy = () => {
    navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="relative">
      <button
        onClick={copy}
        className="absolute top-3 right-3 z-10 flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[11px] font-medium transition-all"
        style={{
          background: "var(--bg-overlay)",
          border: "1px solid var(--border-hover)",
          color: copied ? "var(--success)" : "var(--text-secondary)",
        }}
      >
        {copied ? (
          <>
            <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M20 6L9 17l-5-5"/></svg>
            Copied
          </>
        ) : (
          <>
            <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
            Copy
          </>
        )}
      </button>
      <SyntaxHighlighter
        language="python"
        style={oneDark}
        customStyle={{
          borderRadius: "12px",
          fontSize: "12px",
          maxHeight: "520px",
          background: "var(--bg-base)",
          border: "1px solid var(--border)",
          margin: 0,
          fontFamily: "'JetBrains Mono', monospace",
        }}
        showLineNumbers
        lineNumberStyle={{ color: "var(--text-muted)", minWidth: "2.5em" }}
      >
        {code}
      </SyntaxHighlighter>
    </div>
  );
}

function ReviewTab({ review, score }) {
  const isGood = score >= 7;
  const pct = (score / 10) * 100;

  return (
    <div className="space-y-4">
      {/* Score card */}
      <div
        className="flex items-center gap-6 p-5 rounded-2xl"
        style={{ background: "var(--bg-raised)", border: "1px solid var(--border)" }}
      >
        <div>
          <p
            className="text-[52px] font-bold leading-none tracking-[-0.04em]"
            style={{ color: isGood ? "var(--success)" : "var(--warning)", fontFamily: "'Plus Jakarta Sans', sans-serif" }}
          >
            {score}
          </p>
          <p className="text-[13px]" style={{ color: "var(--text-muted)" }}>out of 10</p>
        </div>
        <div className="flex-1">
          <div
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-[11px] font-semibold mb-3"
            style={{
              background: isGood ? "rgba(16,217,160,0.1)" : "rgba(251,191,36,0.1)",
              border: `1px solid ${isGood ? "rgba(16,217,160,0.25)" : "rgba(251,191,36,0.25)"}`,
              color: isGood ? "var(--success)" : "var(--warning)",
              fontFamily: "'Plus Jakarta Sans', sans-serif",
            }}
          >
            <div className="w-1.5 h-1.5 rounded-full" style={{ background: isGood ? "var(--success)" : "var(--warning)" }} />
            {isGood ? "Accepted" : "Needs Revision"}
          </div>
          {/* Score bar */}
          <div className="w-full h-1.5 rounded-full overflow-hidden" style={{ background: "var(--bg-overlay)" }}>
            <div
              className="h-full rounded-full transition-all duration-700"
              style={{
                width: `${pct}%`,
                background: isGood ? "linear-gradient(90deg, var(--success), #00ff88)" : "linear-gradient(90deg, var(--warning), #ffdd44)",
              }}
            />
          </div>
        </div>
      </div>

      {/* Review text */}
      <div
        className="p-5 rounded-xl"
        style={{ background: "var(--bg-raised)", border: "1px solid var(--border)" }}
      >
        <p
          className="text-[10px] font-semibold uppercase tracking-[0.08em] mb-3"
          style={{ color: "var(--text-muted)", fontFamily: "'Plus Jakarta Sans', sans-serif" }}
        >
          Critic Feedback
        </p>
        <pre
          className="text-[12px] leading-relaxed whitespace-pre-wrap"
          style={{ color: "var(--text-secondary)", fontFamily: "'Inter', sans-serif" }}
        >
          {review}
        </pre>
      </div>
    </div>
  );
}

function Empty({ text }) {
  return (
    <div className="flex flex-col items-center justify-center h-48 gap-3">
      <div
        className="w-10 h-10 rounded-xl flex items-center justify-center"
        style={{ background: "var(--bg-raised)", border: "1px solid var(--border)" }}
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" style={{ color: "var(--text-muted)" }}>
          <circle cx="12" cy="12" r="10"/><path d="M12 8v4M12 16h.01"/>
        </svg>
      </div>
      <p className="text-[12px]" style={{ color: "var(--text-muted)" }}>{text}</p>
    </div>
  );
}
