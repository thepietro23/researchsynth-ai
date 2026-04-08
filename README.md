# ResearchSynth AI

> **Turn any research topic into a full academic paper — automatically.**

ResearchSynth AI is a multi-agent system that takes a single research topic as input and autonomously searches the latest papers, synthesizes a literature review, identifies research gaps, designs an experiment, writes Python code, drafts a paper, and then critiques and revises its own output — all in real time.

---

## What Does It Do?

You type a topic like *"transformer attention mechanisms"*.

The system does the rest:

1. **Searches** arXiv for the most relevant recent papers
2. **Reads** each paper and builds a literature review
3. **Analyses** gaps, contradictions, and key findings across papers
4. **Designs** a concrete experiment to address an identified gap
5. **Generates** runnable Python code implementing that experiment
6. **Writes** a structured academic paper draft
7. **Critiques** its own draft and revises it if quality is below threshold

Everything streams to your browser in real time as each step completes.

---

## Demo

```
Input:  "graph neural networks for drug discovery"

Output:
  ✓ 5 papers retrieved from arXiv
  ✓ Literature review (400 words)
  ✓ 4 research gaps identified
  ✓ Experiment designed (hypothesis + methodology)
  ✓ Python code generated (dataset loading, GNN training, evaluation)
  ✓ Paper draft written (Abstract → Conclusion)
  ✓ Draft reviewed: score 8/10 — no revision needed
```

---

## Architecture

```
User Input (topic)
       │
       ▼
┌─────────────────────────────────────────────────────┐
│                  LangGraph Pipeline                  │
│                                                      │
│  Search ──► Reader ──► Analyst ──► Experiment        │
│  Agent      Agent      Agent       Agent             │
│                                        │             │
│                               CodeGen ◄┘             │
│                               Agent                  │
│                                   │                  │
│                            Writer ◄┘                 │
│                            Agent                     │
│                                │                     │
│                         Critic ◄┘                    │
│                         Agent                        │
│                            │                         │
│              score ≥ 7? ───┤                         │
│                 YES        │ NO (max 2 loops)         │
│                  │         └──► back to Writer        │
│                  ▼                                   │
│             Final Output                             │
└─────────────────────────────────────────────────────┘
       │
       ▼
  React Frontend (real-time SSE streaming)
```

### Agent Responsibilities

| Agent | Input | Output |
|---|---|---|
| **Search** | Topic | 5 arXiv papers + search queries used |
| **Reader** | Papers | Per-paper summaries + combined literature review |
| **Analyst** | Literature review | Research gaps, key findings, contradictions |
| **Experiment** | Gaps | Hypothesis, methodology, dataset, evaluation metrics |
| **CodeGen** | Experiment plan | Runnable Python implementation |
| **Writer** | All previous outputs | Structured paper draft (all sections) |
| **Critic** | Draft | Score 1–10 on 5 criteria, feedback, revision flag |

The **self-evaluation loop** is the key agentic behaviour: if the Critic scores the draft below 7/10, it sends specific feedback back to the Writer for a revision pass (up to 2 iterations).

---

## Features

- **Real-time streaming** — watch each agent complete live in your browser
- **RAG pipeline** — papers are embedded into a local vector database; agents query it semantically rather than passing full text through every prompt
- **MCP integration** — research tools exposed via Model Context Protocol for external agent interoperability
- **Explain Mode** — a panel that explains what each agent is doing and why (RAG, embeddings, gap analysis, self-evaluation) — useful for learning as you research
- **Research history** — previous sessions saved locally, reload any past research
- **Export** — download full results as structured JSON
- **Citation formatting** — APA, IEEE, MLA output from paper metadata
- **Cost analysis** — built-in token counter and USD cost estimate per query

---

## Tech Stack

| Layer | Technology | Why |
|---|---|---|
| LLM | Groq API (llama-3.1-8b-instant) | Fast inference, free tier available |
| Agent framework | LangGraph | Stateful multi-agent orchestration with conditional edges |
| LLM integration | LangChain + langchain-groq | Prompt templates, chains, tool calling |
| Embeddings | sentence-transformers (local) | No API cost, runs on CPU |
| Vector database | ChromaDB | Local, persistent, zero config |
| Paper source | arXiv API | Free, no key required |
| Backend | FastAPI + Uvicorn | Async, SSE streaming support |
| Frontend | React 19 + Vite | Fast dev server, modern tooling |
| Styling | Tailwind CSS 4 | Utility-first, dark theme |

---

## Project Structure

```
researchsynth-ai/
├── backend/
│   ├── agents/
│   │   ├── state.py              # Shared ResearchState (TypedDict)
│   │   ├── orchestrator.py       # LangGraph graph + revision loop
│   │   ├── search_agent.py
│   │   ├── reader_agent.py
│   │   ├── analyst_agent.py
│   │   ├── experiment_agent.py
│   │   ├── codegen_agent.py
│   │   ├── writer_agent.py
│   │   └── critic_agent.py
│   ├── rag/
│   │   ├── vector_store.py       # ChromaDB wrapper
│   │   ├── rag_chain.py          # Query pipeline
│   │   └── chunking.py           # 500-char chunks, 100-char overlap
│   ├── mcp_server/
│   │   ├── server.py
│   │   └── tools/
│   │       ├── arxiv_search.py
│   │       └── knowledge_base.py
│   ├── evaluation/
│   │   ├── ragas_eval.py         # Faithfulness, recall, relevance scores
│   │   ├── benchmarks.py         # p50/p95/p99 latency per agent
│   │   ├── baseline.py           # Single-agent vs multi-agent comparison
│   │   └── cost_analysis.py      # Token usage + USD cost per query
│   ├── utils/
│   │   ├── retry.py              # Exponential backoff decorator
│   │   ├── cache.py              # TTL cache for arXiv results
│   │   └── citations.py          # APA / IEEE / MLA formatter
│   └── api/
│       └── main.py               # FastAPI app (streaming, REST, export)
├── frontend/
│   └── src/
│       ├── App.jsx
│       └── components/
│           ├── TopicInput.jsx
│           ├── AgentStatus.jsx
│           ├── ResultsDashboard.jsx
│           ├── ExplainPanel.jsx
│           └── Sidebar.jsx
├── Dockerfile
├── docker-compose.yml
├── .github/workflows/ci.yml
├── requirements.txt
└── .env.example
```

---

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- A free Groq API key → [console.groq.com](https://console.groq.com)

### 1. Clone and configure

```bash
git clone https://github.com/your-username/researchsynth-ai.git
cd researchsynth-ai
cp .env.example backend/.env
# Edit backend/.env and add your GROQ_API_KEY
```

### 2. Backend

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cd backend
uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```

API docs available at `http://localhost:8000/docs`

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
# Opens at http://localhost:5173
```

### 4. Docker (optional)

```bash
# Requires GROQ_API_KEY set in your shell environment
docker-compose up --build
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/research/stream` | Run pipeline with real-time SSE updates |
| `POST` | `/research/run` | Run pipeline, return result at end |
| `POST` | `/research/export` | Run pipeline, download result as JSON |
| `POST` | `/search` | Quick arXiv search (no full pipeline) |
| `POST` | `/ask` | Query the knowledge base (RAG) |
| `GET` | `/stats` | ChromaDB knowledge base stats |
| `GET` | `/health` | Health check |
| `GET` | `/mcp/tools` | List available MCP tools |

---

## Evaluation

Run the built-in evaluation scripts against any completed research session:

```bash
cd backend

# RAGAS-style quality scores (faithfulness, recall, relevance)
python -m evaluation.ragas_eval --topic "your topic"

# Latency benchmarks (p50/p95/p99 per agent)
python -m evaluation.benchmarks --topic "your topic" --runs 3

# Compare multi-agent vs single-agent baseline
python -m evaluation.baseline --topic "your topic"

# Cost analysis (tokens + USD per query)
python -m evaluation.cost_analysis --runs 10
```

---

## How the RAG Pipeline Works

Rather than passing full paper text into every prompt (which would exceed context limits and cost more), papers are:

1. Chunked into 500-character segments with 100-char overlap
2. Embedded using `sentence-transformers/all-MiniLM-L6-v2` (runs locally, no API cost)
3. Stored in ChromaDB (persisted to disk between sessions)
4. Retrieved semantically — agents query for relevant chunks, not full papers

This means the system can reason across many more papers than would fit in a single prompt.

---

## Contributing

Pull requests welcome. For major changes, open an issue first.

```bash
# Run linting
pip install ruff
ruff check backend/

# Run tests
cd backend && python -m pytest test_*.py -v
```

---

## License

MIT — see [LICENSE](LICENSE)
