import { useState } from "react";
import ReactMarkdown from "react-markdown";
import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { oneDark } from "react-syntax-highlighter/dist/esm/styles/prism";

// ── Tab icons ──────────────────────────────────────────────────────────────────
function TabIconPapers()  { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>; }
function TabIconDoc()     { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>; }
function TabIconSearch()  { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>; }
function TabIconFlask()   { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M9 3H5a2 2 0 0 0-2 2v4m6-6h10a2 2 0 0 1 2 2v4M9 3v11l3 3 3-3V3"/></svg>; }
function TabIconCode()    { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>; }
function TabIconPen()     { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg>; }
function TabIconStar()    { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>; }
function TabIconNotes()   { return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="12" y1="17" x2="8" y2="17"/></svg>; }

const TABS = [
  { id: "papers",     label: "Papers",          icon: <TabIconPapers /> },
  { id: "summaries",  label: "Summaries",        icon: <TabIconNotes /> },
  { id: "summary",    label: "Literature",       icon: <TabIconDoc /> },
  { id: "gaps",       label: "Gaps & Findings",  icon: <TabIconSearch /> },
  { id: "experiment", label: "Experiment",        icon: <TabIconFlask /> },
  { id: "code",       label: "Code",              icon: <TabIconCode /> },
  { id: "draft",      label: "Draft Paper",       icon: <TabIconPen /> },
  { id: "review",     label: "Review",            icon: <TabIconStar /> },
];

export default function ResultsDashboard({ results, onReset }) {
  const [activeTab, setActiveTab] = useState("papers");

  const stats = [
    { label: "Papers",        value: results.papers?.length || 0,                   color: "var(--accent)",   bg: "rgba(91,141,246,0.08)" },
    { label: "Gaps Found",    value: results.gaps?.length || 0,                     color: "var(--error)",    bg: "rgba(255,84,112,0.08)" },
    { label: "Code Lines",    value: results.generated_code?.split("\n").length || 0, color: "var(--warning)", bg: "rgba(251,191,36,0.08)" },
    { label: "Quality Score", value: `${results.review_score || 0}/10`,              color: "var(--success)", bg: "rgba(16,217,160,0.08)" },
  ];

  const handleExport = () => {
    const blob = new Blob([JSON.stringify(results, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `research_${results.topic?.slice(0, 40).replace(/\s+/g, "_") || "export"}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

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
          <p className="text-[12px]" style={{ color: "var(--text-muted)", paddingLeft: "34px" }}>
            "{results.topic}"
          </p>
        </div>

        {/* Export button */}
        <button
          onClick={handleExport}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[12px] font-medium transition-all"
          style={{
            background: "var(--bg-raised)",
            border: "1px solid var(--border)",
            color: "var(--text-secondary)",
            fontFamily: "'Plus Jakarta Sans', sans-serif",
          }}
          onMouseEnter={e => { e.currentTarget.style.borderColor = "var(--border-accent)"; e.currentTarget.style.color = "var(--accent)"; }}
          onMouseLeave={e => { e.currentTarget.style.borderColor = "var(--border)"; e.currentTarget.style.color = "var(--text-secondary)"; }}
          title="Export results as JSON"
        >
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
            <polyline points="7 10 12 15 17 10"/>
            <line x1="12" y1="15" x2="12" y2="3"/>
          </svg>
          Export JSON
        </button>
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
                ? { padding: "7px 12px", borderRadius: "10px", fontSize: "12px", fontWeight: 600,
                    background: "var(--bg-overlay)", color: "var(--text-primary)", border: "1px solid var(--border-hover)" }
                : { padding: "7px 12px", borderRadius: "10px", fontSize: "12px", fontWeight: 500,
                    color: "var(--text-muted)", border: "1px solid transparent" }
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
        {activeTab === "summaries"  && <SummariesTab summaries={results.summaries} />}
        {activeTab === "summary"    && <MarkdownTab content={results.literature_review} />}
        {activeTab === "gaps"       && <GapsTab gaps={results.gaps} findings={results.key_findings} contradictions={results.contradictions} />}
        {activeTab === "experiment" && <MarkdownTab content={results.experiment_plan} />}
        {activeTab === "code"       && <CodeTab code={results.generated_code} topic={results.topic} />}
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

/* ─── Tab Components ─────────────────────────────────────────────────────────── */

function PapersTab({ papers }) {
  if (!papers?.length) return <Empty text="No papers found." />;
  return (
    <div className="space-y-3">
      {papers.map((p, i) => (
        <div
          key={i}
          className="p-4 rounded-xl transition-all duration-150"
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
              <div className="flex items-center gap-2 mb-2 flex-wrap">
                <span style={{ color: "var(--text-muted)", fontSize: "12px" }}>
                  {p.authors?.slice(0, 3).join(", ")}{p.authors?.length > 3 ? " et al." : ""} · {p.published?.slice(0, 4)}
                </span>
                {p.primary_category && (
                  <span
                    className="text-[10px] font-medium px-2 py-0.5 rounded-full"
                    style={{ background: "rgba(91,141,246,0.08)", color: "var(--accent)", border: "1px solid rgba(91,141,246,0.2)" }}
                  >
                    {p.primary_category}
                  </span>
                )}
                {p.arxiv_id && (
                  <span
                    className="text-[10px] font-mono px-2 py-0.5 rounded-full"
                    style={{ background: "var(--bg-overlay)", color: "var(--text-muted)", border: "1px solid var(--border)" }}
                  >
                    {p.arxiv_id}
                  </span>
                )}
              </div>
              <p style={{ color: "var(--text-secondary)", fontSize: "13px", lineHeight: 1.7 }}>
                {p.abstract?.slice(0, 260)}…
              </p>
            </div>
            {p.pdf_url && (
              <a
                href={p.pdf_url}
                target="_blank"
                rel="noopener noreferrer"
                className="shrink-0 flex items-center gap-1 px-3 py-1.5 rounded-lg text-[11px] font-medium transition-all"
                style={{ background: "rgba(91,141,246,0.08)", border: "1px solid rgba(91,141,246,0.2)", color: "var(--accent)" }}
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

function SummariesTab({ summaries }) {
  const [expanded, setExpanded] = useState(null);
  if (!summaries?.length) return <Empty text="No summaries generated." />;
  return (
    <div className="space-y-3">
      {summaries.map((s, i) => (
        <div
          key={i}
          className="rounded-xl overflow-hidden transition-all duration-200"
          style={{ background: "var(--bg-raised)", border: "1px solid var(--border)" }}
        >
          <button
            onClick={() => setExpanded(expanded === i ? null : i)}
            className="w-full flex items-center justify-between p-4 text-left"
          >
            <div className="flex items-center gap-3 min-w-0">
              <span
                className="shrink-0 w-6 h-6 rounded-lg flex items-center justify-center text-[10px] font-bold"
                style={{ background: "rgba(91,141,246,0.1)", color: "var(--accent)" }}
              >
                {i + 1}
              </span>
              <span
                className="truncate text-[13px] font-semibold"
                style={{ color: "var(--text-primary)", fontFamily: "'Plus Jakarta Sans', sans-serif" }}
              >
                {s.title}
              </span>
            </div>
            <svg
              width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"
              style={{ color: "var(--text-muted)", transform: expanded === i ? "rotate(180deg)" : "rotate(0deg)", transition: "transform 0.2s", flexShrink: 0 }}
            >
              <path d="M6 9l6 6 6-6"/>
            </svg>
          </button>
          {expanded === i && s.summary && (
            <div className="px-4 pb-4">
              <div
                className="p-3 rounded-xl text-[12px] leading-relaxed"
                style={{ background: "var(--bg-overlay)", color: "var(--text-secondary)", borderLeft: "2px solid var(--accent)" }}
              >
                <ReactMarkdown>{s.summary}</ReactMarkdown>
              </div>
              {s.arxiv_id && (
                <p className="text-[10px] mt-2" style={{ color: "var(--text-muted)", fontFamily: "'JetBrains Mono', monospace" }}>
                  arXiv: {s.arxiv_id}
                </p>
              )}
            </div>
          )}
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
    { title: "Research Gaps",   items: gaps,          color: "var(--error)",   bg: "rgba(255,84,112,0.06)",  border: "rgba(255,84,112,0.15)",  icon: "🔍" },
    { title: "Key Findings",    items: findings,      color: "var(--success)", bg: "rgba(16,217,160,0.06)",  border: "rgba(16,217,160,0.15)",  icon: "✓"  },
    { title: "Contradictions",  items: contradictions,color: "var(--warning)", bg: "rgba(251,191,36,0.06)",  border: "rgba(251,191,36,0.15)",  icon: "!"  },
  ];
  const hasContent = sections.some(s => s.items?.length);
  if (!hasContent) return <Empty text="No analysis available." />;
  return (
    <div className="space-y-8">
      {sections.map(({ title, items, color, bg, border }) =>
        items?.length ? (
          <div key={title}>
            <h3
              className="text-[12px] font-bold mb-3 uppercase tracking-[0.06em]"
              style={{ color, fontFamily: "'Plus Jakarta Sans', sans-serif" }}
            >
              {title} ({items.length})
            </h3>
            <div className="space-y-2">
              {items.map((item, i) => (
                <div
                  key={i}
                  className="flex gap-3 p-3.5 rounded-xl"
                  style={{ background: bg, border: `1px solid ${border}` }}
                >
                  <span
                    className="text-[10px] font-bold shrink-0 w-5 h-5 rounded-full flex items-center justify-center"
                    style={{ background: `${border}`, color }}
                  >
                    {i + 1}
                  </span>
                  <p className="text-[12.5px] leading-relaxed" style={{ color: "var(--text-secondary)" }}>{item}</p>
                </div>
              ))}
            </div>
          </div>
        ) : null
      )}
    </div>
  );
}

function CodeTab({ code, topic }) {
  const [copied, setCopied] = useState(false);
  if (!code) return <Empty text="No code generated." />;

  const copy = () => {
    navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const download = () => {
    const blob = new Blob([code], { type: "text/x-python" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `experiment_${(topic || "code").slice(0, 30).replace(/\s+/g, "_")}.py`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="relative">
      {/* Toolbar */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full" style={{ background: "var(--accent)" }} />
          <span className="text-[11px] font-mono" style={{ color: "var(--text-muted)" }}>
            {code.split("\n").length} lines · Python
          </span>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={download}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[11px] font-medium transition-all"
            style={{ background: "var(--bg-overlay)", border: "1px solid var(--border-hover)", color: "var(--text-secondary)" }}
            onMouseEnter={e => { e.currentTarget.style.color = "var(--success)"; e.currentTarget.style.borderColor = "rgba(16,217,160,0.3)"; }}
            onMouseLeave={e => { e.currentTarget.style.color = "var(--text-secondary)"; e.currentTarget.style.borderColor = "var(--border-hover)"; }}
          >
            <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
              <polyline points="7 10 12 15 17 10"/>
              <line x1="12" y1="15" x2="12" y2="3"/>
            </svg>
            .py
          </button>
          <button
            onClick={copy}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[11px] font-medium transition-all"
            style={{
              background: "var(--bg-overlay)",
              border: "1px solid var(--border-hover)",
              color: copied ? "var(--success)" : "var(--text-secondary)",
            }}
          >
            {copied ? (
              <><svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M20 6L9 17l-5-5"/></svg> Copied</>
            ) : (
              <><svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg> Copy</>
            )}
          </button>
        </div>
      </div>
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
  const pct = Math.max(0, Math.min(100, (score / 10) * 100));

  // Parse structured fields from review text
  const lines = (review || "").split("\n");
  const feedbackLine  = lines.find(l => l.startsWith("Feedback:"))?.slice(10).trim() || "";
  const strengthsLine = lines.find(l => l.startsWith("Strengths:"))?.slice(10).trim() || "";
  const weaknessLine  = lines.find(l => l.startsWith("Weaknesses:"))?.slice(11).trim() || "";

  return (
    <div className="space-y-4">
      {/* Score card */}
      <div
        className="flex items-center gap-6 p-5 rounded-2xl"
        style={{ background: "var(--bg-raised)", border: "1px solid var(--border)" }}
      >
        <div>
          <p
            style={{
              color: isGood ? "var(--success)" : "var(--warning)",
              fontFamily: "'Plus Jakarta Sans', sans-serif",
              fontSize: "52px",
              fontWeight: 800,
              lineHeight: 1,
              letterSpacing: "-0.04em",
            }}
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
          <div className="w-full h-2 rounded-full overflow-hidden" style={{ background: "var(--bg-overlay)" }}>
            <div
              className="h-full rounded-full transition-all duration-700"
              style={{
                width: `${pct}%`,
                background: isGood
                  ? "linear-gradient(90deg, var(--success), #00ff88)"
                  : "linear-gradient(90deg, var(--warning), #ffdd44)",
              }}
            />
          </div>
        </div>
      </div>

      {/* Parsed feedback sections */}
      {feedbackLine && (
        <div className="p-4 rounded-xl" style={{ background: "var(--bg-raised)", border: "1px solid var(--border)" }}>
          <p className="text-[10px] font-semibold uppercase tracking-[0.08em] mb-2" style={{ color: "var(--text-muted)", fontFamily: "'Plus Jakarta Sans', sans-serif" }}>
            Feedback
          </p>
          <p className="text-[13px] leading-relaxed" style={{ color: "var(--text-secondary)" }}>{feedbackLine}</p>
        </div>
      )}

      {strengthsLine && (
        <div className="p-4 rounded-xl" style={{ background: "rgba(16,217,160,0.04)", border: "1px solid rgba(16,217,160,0.15)" }}>
          <p className="text-[10px] font-semibold uppercase tracking-[0.08em] mb-2" style={{ color: "var(--success)", fontFamily: "'Plus Jakarta Sans', sans-serif" }}>
            Strengths
          </p>
          <p className="text-[12.5px] leading-relaxed" style={{ color: "var(--text-secondary)" }}>{strengthsLine}</p>
        </div>
      )}

      {weaknessLine && (
        <div className="p-4 rounded-xl" style={{ background: "rgba(255,84,112,0.04)", border: "1px solid rgba(255,84,112,0.15)" }}>
          <p className="text-[10px] font-semibold uppercase tracking-[0.08em] mb-2" style={{ color: "var(--error)", fontFamily: "'Plus Jakarta Sans', sans-serif" }}>
            Weaknesses
          </p>
          <p className="text-[12.5px] leading-relaxed" style={{ color: "var(--text-secondary)" }}>{weaknessLine}</p>
        </div>
      )}

      {/* Raw review fallback if parsing yielded nothing */}
      {!feedbackLine && review && (
        <div className="p-5 rounded-xl" style={{ background: "var(--bg-raised)", border: "1px solid var(--border)" }}>
          <p className="text-[10px] font-semibold uppercase tracking-[0.08em] mb-3" style={{ color: "var(--text-muted)", fontFamily: "'Plus Jakarta Sans', sans-serif" }}>
            Critic Feedback
          </p>
          <pre className="text-[12px] leading-relaxed whitespace-pre-wrap" style={{ color: "var(--text-secondary)", fontFamily: "'Inter', sans-serif" }}>
            {review}
          </pre>
        </div>
      )}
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
