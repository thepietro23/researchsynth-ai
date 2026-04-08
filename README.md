# ResearchSynth AI

A 7-agent multi-agent research platform that automates academic literature review, gap analysis, experiment design, code generation, and paper writing using LangGraph, RAG, and the Groq LLM API.

---

## What Has Been Built

### Backend (Python / FastAPI)

**7 Specialized LangGraph Agents** in a sequential pipeline with a self-evaluation loop:

| Agent | Role |
|---|---|
| `search_agent.py` | Expands user topic into 3 queries, searches arXiv, deduplicates results |
| `reader_agent.py` | Stores papers in ChromaDB, summarizes each paper, writes combined literature review |
| `analyst_agent.py` | Identifies 3–5 research gaps, key findings, and contradictions across papers |
| `experiment_agent.py` | Designs a concrete experiment (hypothesis, methodology, dataset, metrics) |
| `codegen_agent.py` | Generates runnable Python code implementing the experiment |
| `writer_agent.py` | Assembles all outputs into a structured academic paper draft |
| `critic_agent.py` | Scores draft 1–10 on 5 criteria; loops back to Writer if score < 7 (max 2 revisions) |

**Orchestration** (`orchestrator.py`): LangGraph `StateGraph` with shared `ResearchState` TypedDict. Conditional edge after Critic triggers revision loop.

**RAG Pipeline** (`rag/`):
- ChromaDB (local, persistent) as vector store
- `sentence-transformers/all-MiniLM-L6-v2` for embeddings (free, runs locally)
- Text chunked at 500 chars with 100-char overlap

**MCP Server** (`mcp_server/`): Exposes research tools (`search_arxiv`, `store_papers`, `query_knowledge_base`) in Model Context Protocol format for external agent interoperability.

**API** (`api/main.py`): FastAPI with:
- `POST /research/stream` — SSE streaming with real-time agent updates
- `POST /research/run` — Full pipeline, returns on completion
- `POST /search` — Quick arXiv search
- `POST /ask` — Query the knowledge base (RAG)
- `GET /stats` — ChromaDB stats
- `GET /health` — Health check

### Frontend (React + Vite + Tailwind CSS)

| Component | Description |
|---|---|
| `TopicInput.jsx` | Input form with 6 topic suggestions |
| `AgentStatus.jsx` | Live progress bar + per-agent status cards |
| `ResultsDashboard.jsx` | 7-tab results view (Papers, Review, Gaps, Experiment, Code, Draft, Critic) |
| `ExplainPanel.jsx` | Educational panel explaining each agent step (RAG, embeddings, gap analysis, etc.) |
| `Sidebar.jsx` | Research history with load/delete, persisted in localStorage |

**UI**: Dark theme, purple–blue gradient accent, glass-morphism cards, syntax-highlighted code, markdown rendering.

---

## Tech Stack

| Layer | Technology |
|---|---|
| LLM | Groq API (`llama-3.1-8b-instant`) |
| Agent Framework | LangGraph |
| LLM Integration | LangChain + langchain-groq |
| Embeddings | sentence-transformers (local) |
| Vector DB | ChromaDB (local, persistent) |
| Paper Source | arXiv API |
| Backend | FastAPI + Uvicorn |
| Frontend | React 19 + Vite |
| Styling | Tailwind CSS 4 |
| Code Highlight | react-syntax-highlighter |
| Markdown | react-markdown |

---

## Project Structure

```
rsai1/
├── backend/
│   ├── agents/
│   │   ├── state.py              # ResearchState TypedDict
│   │   ├── orchestrator.py       # LangGraph pipeline
│   │   ├── search_agent.py
│   │   ├── reader_agent.py
│   │   ├── analyst_agent.py
│   │   ├── experiment_agent.py
│   │   ├── codegen_agent.py
│   │   ├── writer_agent.py
│   │   └── critic_agent.py
│   ├── rag/
│   │   ├── vector_store.py       # ChromaDB wrapper
│   │   ├── rag_chain.py          # RAG query pipeline
│   │   └── chunking.py           # Text chunking
│   ├── mcp_server/
│   │   ├── server.py             # MCP FastAPI endpoints
│   │   └── tools/
│   │       ├── arxiv_search.py
│   │       └── knowledge_base.py
│   ├── api/
│   │   └── main.py               # Main FastAPI app (SSE + REST)
│   ├── data/chromadb/            # Persistent vector store
│   ├── config.py
│   ├── .env                      # GROQ_API_KEY here
│   └── test_*.py                 # 5 test scripts
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   └── components/
│   │       ├── TopicInput.jsx
│   │       ├── AgentStatus.jsx
│   │       ├── ResultsDashboard.jsx
│   │       ├── ExplainPanel.jsx
│   │       └── Sidebar.jsx
│   ├── vite.config.js            # /api proxy → localhost:8000
│   └── package.json
├── docs/dissertation/
├── requirements.txt
└── LICENSE
```

---

## Setup & Running

### Prerequisites
- Python 3.11+
- Node.js 18+
- Groq API key (free at [console.groq.com](https://console.groq.com))

### Backend

```bash
# From project root
python -m venv venv
venv/Scripts/activate          # Windows
# source venv/bin/activate     # Linux/Mac

pip install -r requirements.txt

# Create backend/.env
echo "GROQ_API_KEY=your_key_here" > backend/.env

cd backend
uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# Opens at http://localhost:5173
```

Frontend proxies all `/api/*` requests to `http://localhost:8000` via Vite config.

---

## What Is Working

- [x] Full 7-agent pipeline (search → read → analyse → experiment → codegen → write → critique)
- [x] Self-evaluation loop (Critic scores draft; revision if score < 7, max 2 loops)
- [x] RAG with ChromaDB + local sentence-transformer embeddings
- [x] arXiv API search with query expansion
- [x] SSE streaming for real-time frontend updates
- [x] MCP server exposing research tools
- [x] React UI with live agent status, tabbed results, research history
- [x] ExplainPanel — educational explanations for each agent step
- [x] Syntax-highlighted generated Python code
- [x] Markdown-rendered literature reviews and paper drafts

## What Is Pending

- [ ] Full PDF text extraction (currently abstract only)
- [ ] Sandboxed code execution for generated scripts
- [ ] RAGAS evaluation metrics and latency benchmarks
- [ ] Dockerization + CI/CD pipeline
- [ ] Cost analysis per query
- [ ] Single-agent baseline comparison
- [ ] Export results as PDF/Word/JSON
- [ ] User authentication + persistent result storage
- [ ] Production deployment (backend: Railway/Render, frontend: Vercel)

---

## Key Design Decisions

- **Groq over OpenAI**: Free tier with fast inference (llama-3.1-8b-instant), no cost for development.
- **Local embeddings**: `sentence-transformers` avoids API calls for every chunk, keeping RAG free.
- **Self-evaluation loop**: Critic agent creates genuine agentic behavior beyond a simple chain.
- **ExplainPanel**: Transforms the tool into a learning platform, explaining RAG, embeddings, tool calling, gap analysis, etc. in real time.
- **MCP integration**: Enables other AI systems to call the research tools as a standard interface.

---

## License

MIT
