# ResearchSynth AI — Update Log

All notable changes to this project are tracked here.
Format: `[vX.Y.Z] YYYY-MM-DD — <summary>`

---

## [v1.2.0] 2026-04-08 — Evaluation, DevOps & Production Hardening

### Added — Evaluation Framework (`backend/evaluation/`)
- **`ragas_eval.py`** — RAGAS-style evaluation with 3 metrics:
  - *Faithfulness* (0–1): Does the literature review only claim things supported by retrieved chunks?
  - *Context Recall* (0–1): Are key findings traceable back to the knowledge base?
  - *Answer Relevance* (0–1): Is the review on-topic for the user's query?
  - Combined `ragas_score` = arithmetic mean of the three; LLM-as-judge via same Groq model.
- **`benchmarks.py`** — Latency profiler for each agent and the full pipeline:
  - Reports p50, p95, p99 percentiles over N runs.
  - Supports single-agent isolation benchmarking (`--agent search --runs 5`).
- **`baseline.py`** — Single-agent vs multi-agent comparison:
  - Naive baseline: entire research task in one LLM prompt.
  - Compares word count, gaps identified, code presence, wall-clock time, and Critic score.
  - Generates structured comparison report showing where multi-agent wins.
- **`cost_analysis.py`** — Token and USD cost breakdown per query:
  - Per-agent token estimates (input + output, including revision loop weighting).
  - Reports cost per query, per 1000 queries, for N runs.
  - Based on Groq pricing: $0.05/M input, $0.08/M output tokens.

### Added — DevOps
- **`Dockerfile`** — Production-ready backend container (python:3.11-slim, health check).
- **`docker-compose.yml`** — Orchestrates backend + frontend; persistent ChromaDB volume.
- **`.github/workflows/ci.yml`** — GitHub Actions CI pipeline:
  - Lints Python with `ruff`.
  - Runs backend tests on push to `main`/`develop`.
  - Builds and validates frontend (`npm ci && npm run build`).
  - Docker build validation step.

### Added — API Improvements (`backend/api/main.py`)
- **Rate limiting middleware**: max 10 `/research/*` requests per IP per 60 seconds; returns HTTP 429.
- **Request logging middleware**: logs every request with method, path, status, and latency (ms).
- **Structured logging**: file + console handler writing to `backend/researchsynth.log`.
- **Input validation** (Pydantic validators):
  - `topic`: non-empty, 3–300 chars.
  - `query`: non-empty, max 200 chars.
  - `max_papers`: clamped to 1–20.
- **`POST /research/export`**: Runs the full pipeline and returns a structured JSON export with `Content-Disposition: attachment` header for direct download.

### Added — Utilities (`backend/utils/`)
- **`retry.py`** — `@with_retry` decorator with exponential backoff (configurable attempts, delay, factor). Handles Groq rate limits and transient network errors.
- **`citations.py`** — Citation formatter supporting APA 7th, IEEE, and MLA 9th edition:
  - Handles author truncation per style rules.
  - `format_citations(papers, style)` returns list of strings.
  - `build_references_section(papers, style)` returns a full References block.
- **`cache.py`** — Thread-safe TTL cache (`TTLCache`) with LRU eviction:
  - `search_cache`: 30-min TTL for arXiv results (prevents re-hitting API for same topic).
  - `rag_cache`: 5-min TTL for RAG queries.

### Added — Templates
- **`.env.example`** — Documents all required and optional environment variables for new developers.

---

## [v1.1.0] 2026-04-07 — README & Environment Reset

### Changed
- **`README.md`** — Rewritten from scratch with full project analysis:
  - Complete agent pipeline table.
  - Tech stack matrix.
  - Full project directory tree.
  - Setup instructions (backend + frontend).
  - "What Is Working" / "What Is Pending" checklists.
  - Key design decisions section.

### Changed
- Deleted old `venv` and `venv311` virtual environments.
- Created fresh `venv` from `requirements.txt`.

---

## [v1.0.0] 2026-04-06 — Initial Working System

### Core Pipeline
- **7 LangGraph agents** in sequential pipeline: Search → Reader → Analyst → Experiment → CodeGen → Writer → Critic.
- **Self-evaluation loop**: Critic scores draft 1–10; if score < 7 and iteration < 2, loops back to Writer.
- **Shared `ResearchState`** TypedDict flowing through all agents.

### RAG
- ChromaDB vector store (local, persistent) with `sentence-transformers/all-MiniLM-L6-v2` embeddings.
- Text chunking at 500 chars with 100-char overlap.
- Semantic search over paper abstracts.

### MCP Server
- FastAPI-based MCP endpoint exposing: `search_arxiv`, `store_papers`, `query_knowledge_base`, `get_stats`.

### API
- FastAPI with SSE streaming (`/research/stream`) and full-pipeline endpoint (`/research/run`).
- CORS enabled for React frontend.

### Frontend
- React 19 + Vite + Tailwind CSS 4.
- Components: `TopicInput`, `AgentStatus`, `ResultsDashboard` (7 tabs), `ExplainPanel`, `Sidebar`.
- Real-time agent status updates via SSE.
- Research history persisted in `localStorage`.
- ExplainPanel: educational explanations for each agent step (RAG, embeddings, tool calling, etc.).

### Config
- Groq API (`llama-3.1-8b-instant`) as LLM (free tier, fast inference).
- arXiv API for paper retrieval (free, no key needed).
- `python-dotenv` for environment management.

---

## Pending (Roadmap)

| Priority | Item |
|---|---|
| HIGH | Full PDF text extraction (currently abstract only) |
| HIGH | Sandboxed code execution for generated Python |
| HIGH | Fairness/safety filter on generated research |
| MED | RAGAS evaluation integrated into pipeline output (auto-run after completion) |
| MED | Agent accuracy metrics (compare gap list vs human-labeled ground truth) |
| MED | Production deployment (backend: Railway/Render, frontend: Vercel) |
| LOW | Fine-tuned model for domain-specific research (vs generic llama-3.1-8b) |
| LOW | Citation graph visualization |
| LOW | Multi-topic comparison mode |
| LOW | PDF/Word export of draft paper |
| LOW | User authentication + persistent result storage |
