# Backend Checkup — ResearchSynth AI

> Last updated: 2026-04-08 | Version: 1.2.0

---

## System Status

| Component | Status | Notes |
|-----------|--------|-------|
| FastAPI server | OK | `uvicorn api.main:app --reload` |
| Groq LLM | OK | `llama-3.1-8b-instant`, key in `.env` |
| ChromaDB | OK | Persists to `data/chromadb/` |
| Sentence-Transformers | OK | Local model at `data/models/all-MiniLM-L6-v2/` |
| MCP Server | OK | arXiv tool callable via `/mcp/tools` |
| All 7 agents | OK | Fully tested end-to-end |

---

## Agent Pipeline

```
Search → Reader → Analyst → Experiment → CodeGen → Writer → Critic
                                                              ↓
                                                     (score < 7?) → Writer (max 2x)
                                                              ↓
                                                           END
```

### Agent Status

| Agent | File | Log Prefix | Tested |
|-------|------|-----------|--------|
| Search | `agents/search_agent.py` | `[Search]` | Yes — 5 papers |
| Reader | `agents/reader_agent.py` | `[Reader]` | Yes — 5 summaries |
| Analyst | `agents/analyst_agent.py` | `[Analyst]` | Yes — gaps + findings |
| Experiment | `agents/experiment_agent.py` | `[Experiment]` | Yes |
| CodeGen | `agents/codegen_agent.py` | `[CodeGen]` | Yes — 145 lines |
| Writer | `agents/writer_agent.py` | `[Writer]` | Yes |
| Critic | `agents/critic_agent.py` | `[Critic]` | Yes — score 7/10, ACCEPT |

---

## API Endpoints

All endpoints tested with server on `http://127.0.0.1:8000`.

| Method | Path | Status | Description |
|--------|------|--------|-------------|
| GET | `/` | OK | Version info (1.2.0) |
| GET | `/health` | OK | Health check |
| GET | `/stats` | OK | Model + ChromaDB info |
| GET | `/mcp/tools` | OK | Lists arXiv tool |
| POST | `/search` | OK | Direct arXiv search |
| POST | `/ask` | OK | Single-shot RAG Q&A |
| POST | `/research/stream` | OK | SSE streaming pipeline |
| POST | `/research/run` | OK | Blocking full pipeline |
| POST | `/research/export` | OK | Export results as JSON |

### Rate Limiting
- 10 requests/minute per IP (via middleware)
- 429 response when exceeded

---

## Environment Setup

### Required `.env` (in `backend/`)
```
GROQ_API_KEY=<your_key>
TRANSFORMERS_OFFLINE=1
HF_HUB_OFFLINE=1
```

`TRANSFORMERS_OFFLINE=1` and `HF_HUB_OFFLINE=1` are critical on startup — without them, sentence-transformers makes 15+ HTTP requests to HuggingFace on every server start.

### Local Model
The embedding model must be at:
```
backend/data/models/all-MiniLM-L6-v2/
  config.json
  tokenizer.json
  vocab.txt
  model.safetensors   ← 90.9 MB — must not be 0 bytes
  modules.json
  special_tokens_map.json
  tokenizer_config.json
```

If `model.safetensors` is 0 bytes (Windows symlink issue), download again:
```python
import requests, os
url = "https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/main/pytorch_model.bin"
# or the safetensors variant
```

---

## Module Import Check

All 15 modules import cleanly:
```
config                   OK
api.main                 OK
agents.state             OK
agents.search_agent      OK
agents.reader_agent      OK
agents.analyst_agent     OK
agents.experiment_agent  OK
agents.codegen_agent     OK
agents.writer_agent      OK
agents.critic_agent      OK
agents.orchestrator      OK
rag.vector_store         OK
rag.chunking             OK
mcp_server.tools.arxiv_search  OK
```

---

## Known Issues (Fixed)

| Issue | Root Cause | Fix Applied |
|-------|-----------|-------------|
| `/stats` → 500 error | `model.safetensors` was 0 bytes (Windows symlink) | Downloaded file via `requests` directly |
| `UnicodeEncodeError` on Windows | Emoji in `print()` and log strings (cp1252) | Replaced all emoji with `[AgentName]` prefix |
| HuggingFace 15+ HTTP calls on startup | sentence-transformers checks for updates | `TRANSFORMERS_OFFLINE=1` in `.env` + `config.py` |
| Version mismatch (`/` returned `1.0.0`) | Forgot to update root endpoint | Fixed to `1.2.0` |

---

## Directory Structure

```
backend/
├── api/
│   └── main.py          # FastAPI app, all endpoints, rate limiting
├── agents/
│   ├── state.py         # TypedDict for LangGraph state
│   ├── orchestrator.py  # LangGraph graph builder
│   ├── search_agent.py
│   ├── reader_agent.py
│   ├── analyst_agent.py
│   ├── experiment_agent.py
│   ├── codegen_agent.py
│   ├── writer_agent.py
│   └── critic_agent.py
├── rag/
│   ├── vector_store.py  # ChromaDB + sentence-transformers
│   └── chunking.py      # Paper chunking for RAG
├── mcp_server/
│   └── tools/
│       └── arxiv_search.py  # arXiv API wrapper
├── evaluation/
│   ├── ragas_eval.py    # RAGAS-style metrics
│   ├── benchmarks.py    # p50/p95/p99 latency
│   ├── baseline.py      # Single vs multi-agent comparison
│   └── cost_analysis.py # Token + cost estimates
├── utils/
│   ├── retry.py         # @with_retry exponential backoff
│   ├── cache.py         # TTLCache (search: 30min, rag: 5min)
│   └── citations.py     # APA / IEEE / MLA formatter
├── data/
│   ├── chromadb/        # Persistent vector DB
│   └── models/
│       └── all-MiniLM-L6-v2/  # Local embedding model
├── config.py            # Env vars, offline flags
├── .env                 # Secrets (not committed)
└── CHECKUP.md           # This file
```

---

## How to Run

```bash
cd backend
source venv/Scripts/activate   # Windows: venv\Scripts\activate
uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```

Test health:
```bash
curl http://127.0.0.1:8000/health
```
