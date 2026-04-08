const EXPLANATIONS = {
  search: {
    title: "Search Agent",
    subtitle: "Step 01 — Discovery",
    what: "Searches arXiv — the world's largest open research repository — for papers matching your topic.",
    how: "Uses the LLM to generate 3 smart queries (broad, specific, related work), runs all three, then deduplicates results by arxiv_id.",
    why: "A single query misses papers. Multiple queries with deduplication gives better coverage with no duplicates.",
    concepts: [
      { term: "arXiv",          desc: "Free preprint repository with 2M+ scientific papers" },
      { term: "Query Expansion", desc: "Generating multiple queries from one topic for better recall" },
      { term: "Tool Calling",    desc: "LLM decides which function to call and what arguments to pass" },
    ],
  },
  reader: {
    title: "Reader Agent",
    subtitle: "Step 02 — Comprehension",
    what: "Reads all found papers and creates structured summaries plus a combined literature review.",
    how: "Papers are chunked → embedded using sentence-transformers → stored in ChromaDB → LLM queries relevant chunks per paper.",
    why: "LLMs have token limits — they can't read full papers. RAG lets them use only the most relevant sections.",
    concepts: [
      { term: "RAG",              desc: "Retrieval Augmented Generation — ground answers in retrieved documents" },
      { term: "Embeddings",       desc: "Vectors representing meaning — similar sentences have similar vectors" },
      { term: "ChromaDB",         desc: "Local vector database for semantic similarity search" },
    ],
  },
  analyst: {
    title: "Analyst Agent",
    subtitle: "Step 03 — Critical Analysis",
    what: "Critically reads the literature to surface gaps, key findings, and contradictions.",
    how: "Cross-references all summaries, looking for what's unanswered and where papers disagree. Returns structured JSON.",
    why: "Finding research gaps is the hardest part of a literature review — this automates weeks of reading.",
    concepts: [
      { term: "Gap Analysis",      desc: "Identifying unanswered questions — opportunities for new research" },
      { term: "Structured Output", desc: "Forcing LLM to return JSON instead of free-form text" },
    ],
  },
  experiment: {
    title: "Experiment Agent",
    subtitle: "Step 04 — Design",
    what: "Designs a concrete experiment to address the most important identified research gap.",
    how: "Takes the gap list → proposes a hypothesis, methodology, dataset choice, baselines, and evaluation metrics.",
    why: "A well-designed experiment is the backbone of a publishable paper — this bridges gap to implementation.",
    concepts: [
      { term: "Hypothesis",  desc: "A testable, falsifiable prediction about what the experiment will find" },
      { term: "Baselines",   desc: "Existing methods you compare against to prove improvement" },
      { term: "Ablation",    desc: "Removing one variable at a time to understand each component's contribution" },
    ],
  },
  codegen: {
    title: "CodeGen Agent",
    subtitle: "Step 05 — Implementation",
    what: "Generates complete, commented Python code that implements the experiment plan.",
    how: "Translates the experiment specification into runnable code: imports, data loading, preprocessing, model, evaluation.",
    why: "Bridges the gap between experimental design and actual implementation — makes the research immediately reproducible.",
    concepts: [
      { term: "Code Generation",  desc: "Using LLMs to write functional, executable code" },
      { term: "Reproducibility",  desc: "Generated code ensures the experiment can be exactly replicated" },
    ],
  },
  writer: {
    title: "Writer Agent",
    subtitle: "Step 06 — Synthesis",
    what: "Assembles all previous agent outputs into a complete, structured academic paper draft.",
    how: "Takes summaries, gaps, experiment plan, and code → writes all standard sections in academic tone with proper citations.",
    why: "Creates a strong first draft from structured data — far better than starting from scratch.",
    concepts: [
      { term: "Academic Writing", desc: "Formal, precise scientific prose with citations and hedged claims" },
      { term: "Paper Structure",  desc: "Abstract → Introduction → Related Work → Method → Results → Conclusion" },
    ],
  },
  critic: {
    title: "Critic Agent",
    subtitle: "Step 07 — Self-Evaluation",
    what: "Reviews the draft and decides: ACCEPT or REVISE. Creates a genuine self-improvement loop.",
    how: "Scores on 5 criteria (structure, depth, coverage, gap analysis, clarity). If score < 7 → sends back to Writer for revision.",
    why: "Without self-evaluation, AI generates once and hopes. With this loop, the system actively improves its own output.",
    concepts: [
      { term: "Self-Evaluation",      desc: "What makes this system truly 'agentic' — it checks its own work" },
      { term: "Iterative Refinement", desc: "Multiple revision rounds until quality threshold is met" },
      { term: "Reflection",           desc: "AI assessing the quality of its own output before delivering" },
    ],
  },
};

const SUMMARY_TECHNIQUES = [
  { term: "RAG",             desc: "For paper retrieval" },
  { term: "Multi-Agent",     desc: "Task decomposition" },
  { term: "MCP Protocol",    desc: "arXiv tool access" },
  { term: "Self-Evaluation", desc: "Quality assurance" },
  { term: "LangGraph",       desc: "Agent orchestration" },
];

export default function ExplainPanel({ activeAgent, stage }) {
  const info = EXPLANATIONS[activeAgent] || null;

  return (
    <div>
      {/* Header */}
      <div className="flex items-center gap-2.5 mb-5">
        <div className="w-1.5 h-1.5 rounded-full animate-pulse-slow" style={{ background: "var(--accent)" }} />
        <h3
          style={{
            color: "var(--accent)",
            fontFamily: "'Plus Jakarta Sans', sans-serif",
            fontSize: "11px",
            fontWeight: 700,
            letterSpacing: "0.1em",
            textTransform: "uppercase",
          }}
        >
          Explain Mode
        </h3>
      </div>

      {/* Welcome / idle */}
      {!info && stage === "input" && (
        <div className="space-y-4">
          <p style={{ color: "var(--text-primary)", fontFamily: "'Plus Jakarta Sans', sans-serif", fontSize: "15px", fontWeight: 700, letterSpacing: "-0.01em" }}>
            Learn while you research
          </p>
          <p style={{ color: "var(--text-secondary)", fontSize: "13.5px", lineHeight: 1.7 }}>
            As each agent runs, this panel explains what it's doing and why — teaching you the AI concepts powering the system.
          </p>
          <div
            className="p-3.5 rounded-xl"
            style={{ background: "var(--bg-raised)", border: "1px solid var(--border)" }}
          >
            <p className="text-[11px]" style={{ color: "var(--text-muted)" }}>
              Start a research topic to see real-time explanations.
            </p>
          </div>
        </div>
      )}

      {/* Results summary */}
      {!info && stage === "results" && (
        <div className="space-y-4">
          <div
            className="flex items-center gap-2 px-3 py-2 rounded-lg"
            style={{ background: "rgba(16,217,160,0.08)", border: "1px solid rgba(16,217,160,0.2)" }}
          >
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="var(--success)" strokeWidth="2.5">
              <path d="M20 6L9 17l-5-5"/>
            </svg>
            <p className="text-[12px] font-semibold" style={{ color: "var(--success)", fontFamily: "'Plus Jakarta Sans', sans-serif" }}>
              Pipeline Complete
            </p>
          </div>
          <p className="text-[12px]" style={{ color: "var(--text-muted)" }}>AI techniques used in this session:</p>
          <div className="space-y-1.5">
            {SUMMARY_TECHNIQUES.map((t) => (
              <div key={t.term} className="flex items-center gap-2.5">
                <div className="w-1 h-1 rounded-full shrink-0" style={{ background: "var(--accent)" }} />
                <span className="text-[12px] font-medium" style={{ color: "var(--text-secondary)" }}>{t.term}</span>
                <span className="text-[11px]" style={{ color: "var(--text-muted)" }}>— {t.desc}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Active agent explanation */}
      {info && (
        <div className="space-y-5 animate-fade-up">
          <div>
            <p
              style={{
                color: "var(--text-muted)",
                fontFamily: "'Plus Jakarta Sans', sans-serif",
                fontSize: "11px",
                fontWeight: 600,
                letterSpacing: "0.08em",
                textTransform: "uppercase",
                marginBottom: "5px",
              }}
            >
              {info.subtitle}
            </p>
            <h4
              style={{
                color: "var(--text-primary)",
                fontFamily: "'Plus Jakarta Sans', sans-serif",
                fontSize: "17px",
                fontWeight: 800,
                letterSpacing: "-0.02em",
              }}
            >
              {info.title}
            </h4>
          </div>

          <Block label="What's happening" color="var(--accent)" text={info.what} />
          <Block label="How it works"     color="var(--accent-purple)" text={info.how} />
          <Block label="Why it matters"   color="var(--success)" text={info.why} />

          {/* Concepts */}
          <div>
            <p
              className="text-[10px] font-semibold uppercase tracking-[0.08em] mb-2.5"
              style={{ color: "var(--warning)", fontFamily: "'Plus Jakarta Sans', sans-serif" }}
            >
              Key Concepts
            </p>
            <div className="space-y-2">
              {info.concepts.map((c) => (
                <div
                  key={c.term}
                  className="p-3 rounded-xl"
                  style={{ background: "var(--bg-raised)", border: "1px solid var(--border)" }}
                >
                  <p
                    style={{
                      color: "var(--text-primary)",
                      fontFamily: "'Plus Jakarta Sans', sans-serif",
                      fontSize: "13px",
                      fontWeight: 700,
                      marginBottom: "3px",
                      letterSpacing: "-0.01em",
                    }}
                  >
                    {c.term}
                  </p>
                  <p style={{ color: "var(--text-muted)", fontSize: "12px", lineHeight: 1.65 }}>{c.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function Block({ label, color, text }) {
  return (
    <div>
      <p
        style={{
          color,
          fontFamily: "'Plus Jakarta Sans', sans-serif",
          fontSize: "11px",
          fontWeight: 700,
          letterSpacing: "0.08em",
          textTransform: "uppercase",
          marginBottom: "6px",
        }}
      >
        {label}
      </p>
      <p style={{ color: "var(--text-secondary)", fontSize: "13px", lineHeight: 1.72 }}>{text}</p>
    </div>
  );
}
