const EXPLANATIONS = {
  search: {
    title: "🔍 Search Agent",
    what: "Searches arXiv (the world's largest open research repository) for papers matching your topic.",
    how: "Uses an LLM to generate 3 smart search queries — one broad, one specific, and one for related work. Then deduplicates results.",
    concepts: [
      { term: "arXiv", desc: "Free repository of scientific paper preprints" },
      { term: "Query Expansion", desc: "Generating multiple queries from one topic for better coverage" },
      { term: "Tool Calling", desc: "LLM decides WHICH tool to use and WHAT arguments to pass" },
    ],
    why: "A single query often misses papers. Multiple queries = better research coverage.",
  },
  reader: {
    title: "📖 Reader Agent",
    what: "Reads all found papers and creates structured summaries + literature review.",
    how: "Papers split into chunks → converted to embeddings → stored in ChromaDB → LLM summarizes each paper.",
    concepts: [
      { term: "RAG", desc: "Retrieval Augmented Generation — finding relevant chunks for the LLM" },
      { term: "Embeddings", desc: "Converting text into vectors for similarity measurement" },
      { term: "Vector Database", desc: "Database optimized for semantic similarity search" },
    ],
    why: "LLMs can't read full papers (token limits). RAG lets us use only the most relevant parts.",
  },
  analyst: {
    title: "🔬 Analyst Agent",
    what: "Critically analyzes literature to find gaps, key findings, and contradictions.",
    how: "Cross-references all paper summaries, looking for what's missing and where papers disagree.",
    concepts: [
      { term: "Gap Analysis", desc: "Identifying unanswered questions — opportunities for new research" },
      { term: "Structured Output", desc: "Making LLM return JSON instead of free text" },
    ],
    why: "Finding gaps is the hardest part of research. This automates weeks of reading.",
  },
  experiment: {
    title: "🧪 Experiment Designer",
    what: "Designs a concrete experiment to address the most promising research gap.",
    how: "Takes gaps + findings → proposes methodology with datasets, baselines, and metrics.",
    concepts: [
      { term: "Hypothesis", desc: "Testable prediction about what the experiment will find" },
      { term: "Baselines", desc: "Existing methods you compare against to prove improvement" },
    ],
    why: "A well-designed experiment is the backbone of any research paper.",
  },
  codegen: {
    title: "💻 Code Generation",
    what: "Generates complete, runnable Python code implementing the experiment.",
    how: "Translates experiment plan into code with imports, data loading, training, evaluation.",
    concepts: [
      { term: "Code Generation", desc: "Using LLMs to write functional code — a powerful GenAI application" },
      { term: "Reproducibility", desc: "Generated code ensures experiments can be exactly reproduced" },
    ],
    why: "Bridges the gap between experiment design and implementation.",
  },
  writer: {
    title: "✍️ Writer Agent",
    what: "Assembles ALL outputs into a structured research paper draft.",
    how: "Takes summaries, gaps, experiment plan → writes complete paper with all standard sections.",
    concepts: [
      { term: "Academic Writing", desc: "Formal style with proper citations" },
      { term: "Paper Structure", desc: "Abstract → Intro → Related Work → Method → Results → Conclusion" },
    ],
    why: "Creates a strong first draft that researchers can refine.",
  },
  critic: {
    title: "🎯 Critic Agent",
    what: "Reviews the draft and decides: ACCEPT or REVISE. Creates a self-improvement loop!",
    how: "Scores on structure, depth, coverage, gap analysis, clarity. If score < 7 → Writer revises.",
    concepts: [
      { term: "Self-Evaluation", desc: "System checks its own work — what makes it truly AGENTIC" },
      { term: "Reflection", desc: "AI assessing quality of its own output" },
      { term: "Iterative Refinement", desc: "Multiple revision rounds until quality threshold met" },
    ],
    why: "Without self-evaluation, AI generates once and hopes. With it, the system IMPROVES itself.",
  },
};

export default function ExplainPanel({ activeAgent, stage }) {
  const info = EXPLANATIONS[activeAgent] || null;

  return (
    <div className="sticky top-0">
      <div className="rounded-2xl border border-[#7C3AED]/20 bg-[#111827] p-5">
        {/* Header */}
        <div className="flex items-center gap-2 mb-5 pb-3 border-b border-[#1E293B]">
          <div className="w-2 h-2 rounded-full animate-pulse"
               style={{ background: "linear-gradient(135deg, #7C3AED, #3B82F6)" }} />
          <h3 className="text-xs font-semibold text-[#7C3AED] uppercase tracking-wider">Explain Mode</h3>
        </div>

        {!info && stage === "input" && (
          <div className="text-sm text-[#94A3B8] space-y-3">
            <p>👋 Welcome to <span className="text-[#7C3AED] font-medium">Explain Mode</span>!</p>
            <p>As the pipeline runs, this panel explains <strong className="text-[#E2E8F0]">what each agent does</strong> and <strong className="text-[#E2E8F0]">why</strong> — teaching you the AI concepts behind the system.</p>
            <p className="text-xs text-[#64748B]">Start a research topic to see explanations.</p>
          </div>
        )}

        {!info && stage === "results" && (
          <div className="text-sm text-[#94A3B8] space-y-3">
            <p className="text-[#22C55E] font-medium">✅ Research Complete</p>
            <p className="text-xs">The system used these AI techniques:</p>
            <div className="space-y-2 mt-3">
              {[
                { term: "RAG", desc: "For paper retrieval" },
                { term: "Multi-Agent", desc: "Task decomposition" },
                { term: "MCP Tools", desc: "arXiv access via protocol" },
                { term: "Self-Evaluation", desc: "Quality assurance loop" },
                { term: "Generative AI", desc: "Content creation" },
              ].map((t) => (
                <div key={t.term} className="flex items-center gap-2 text-xs">
                  <div className="w-1.5 h-1.5 rounded-full" style={{ background: "#7C3AED" }} />
                  <span className="text-[#E2E8F0] font-medium">{t.term}</span>
                  <span className="text-[#64748B]">— {t.desc}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {info && (
          <div className="space-y-5">
            <h4 className="text-base font-bold text-[#F8FAFC]">{info.title}</h4>

            <InfoBlock label="What's happening?" color="#7C3AED" text={info.what} />
            <InfoBlock label="How does it work?" color="#3B82F6" text={info.how} />
            <InfoBlock label="Why important?" color="#22C55E" text={info.why} />

            <div>
              <p className="text-[10px] font-semibold text-[#F59E0B] uppercase tracking-wider mb-2">Key Concepts</p>
              <div className="space-y-2">
                {info.concepts.map((c) => (
                  <div key={c.term} className="p-3 rounded-xl bg-[#0F172A] border border-[#1E293B]">
                    <p className="text-xs font-semibold text-[#E2E8F0]">{c.term}</p>
                    <p className="text-[11px] text-[#64748B] mt-0.5 leading-relaxed">{c.desc}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function InfoBlock({ label, color, text }) {
  return (
    <div>
      <p className="text-[10px] font-semibold uppercase tracking-wider mb-1" style={{ color }}>{label}</p>
      <p className="text-xs text-[#CBD5E1] leading-relaxed">{text}</p>
    </div>
  );
}