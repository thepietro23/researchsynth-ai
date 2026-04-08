"""
ResearchSynth AI — Main API Server

This connects the multi-agent pipeline to the frontend.
Two modes:
1. /research/run — Full pipeline (returns everything at the end)
2. /research/stream — Streaming mode (sends agent updates in real-time via SSE)
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel, Field, field_validator
from typing import Optional
import uvicorn
import json
import asyncio
import sys, os, time, logging
from collections import defaultdict

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

# ── Structured logging ────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(os.path.join(os.path.dirname(__file__), "..", "researchsynth.log")),
    ]
)
logger = logging.getLogger("researchsynth.api")

from agents.state import ResearchState
from agents.search_agent import search_node
from agents.reader_agent import reader_node
from agents.analyst_agent import analyst_node
from agents.experiment_agent import experiment_node
from agents.codegen_agent import codegen_node
from agents.writer_agent import writer_node
from agents.critic_agent import critic_node
from mcp_server.tools.arxiv_search import search_arxiv
from mcp_server.tools.knowledge_base import query_knowledge_base, get_knowledge_base_stats


# ========================
# App Setup
# ========================

app = FastAPI(
    title="ResearchSynth AI",
    description="Autonomous Research Scientist powered by Multi-Agent AI",
    version="1.2.0"
)

# Allow React frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, set specific origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Simple in-memory rate limiter ─────────────────────────────────────────────
_rate_limit_store: dict[str, list[float]] = defaultdict(list)
RATE_LIMIT_WINDOW = 60   # seconds
RATE_LIMIT_MAX    = 10   # max research requests per window per IP

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    """Block IPs that exceed 10 /research/* requests per 60 seconds."""
    if request.url.path.startswith("/research"):
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()
        window_start = now - RATE_LIMIT_WINDOW

        # Prune old timestamps
        _rate_limit_store[client_ip] = [
            t for t in _rate_limit_store[client_ip] if t > window_start
        ]

        if len(_rate_limit_store[client_ip]) >= RATE_LIMIT_MAX:
            logger.warning(f"Rate limit hit for IP {client_ip}")
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many requests. Max 10 research runs per minute."}
            )
        _rate_limit_store[client_ip].append(now)

    return await call_next(request)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log every incoming request with timing."""
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = round((time.perf_counter() - start) * 1000, 1)
    logger.info(f"{request.method} {request.url.path} → {response.status_code} ({elapsed}ms)")
    return response


# ========================
# Request/Response Models
# ========================

class ResearchRequest(BaseModel):
    topic: str = Field(description="Research topic to investigate")
    specific_question: Optional[str] = Field(default=None, description="Specific question")
    max_papers: Optional[int] = Field(default=5, description="Number of papers to fetch")

    @field_validator("topic")
    @classmethod
    def validate_topic(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Topic cannot be empty.")
        if len(v) < 3:
            raise ValueError("Topic must be at least 3 characters.")
        if len(v) > 300:
            raise ValueError("Topic must be under 300 characters.")
        return v

    @field_validator("max_papers")
    @classmethod
    def validate_max_papers(cls, v):
        if v is not None and not (1 <= v <= 20):
            raise ValueError("max_papers must be between 1 and 20.")
        return v


class QuickSearchRequest(BaseModel):
    query: str = Field(description="Search query")
    max_results: Optional[int] = Field(default=5)

    @field_validator("query")
    @classmethod
    def validate_query(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Query cannot be empty.")
        if len(v) > 200:
            raise ValueError("Query must be under 200 characters.")
        return v


class AskRequest(BaseModel):
    question: str = Field(description="Question to ask the knowledge base")

    @field_validator("question")
    @classmethod
    def validate_question(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Question cannot be empty.")
        return v


# ========================
# Helper: Build initial state
# ========================

def build_initial_state(topic: str, question: str = None) -> ResearchState:
    return {
        "topic": topic,
        "specific_question": question,
        "papers": [],
        "search_queries": [],
        "summaries": [],
        "literature_review": "",
        "gaps": [],
        "key_findings": [],
        "contradictions": [],
        "experiment_plan": "",
        "generated_code": "",
        "draft_paper": "",
        "review": "",
        "review_score": 0,
        "needs_revision": False,
        "current_agent": "",
        "agent_logs": [],
        "error": None,
        "iteration": 0
    }


# ========================
# Streaming Pipeline (SSE)
# ========================

def _safe_json(obj) -> str:
    """Serialize obj to JSON string, converting non-serializable values to str."""
    def default(o):
        return str(o)
    return json.dumps(obj, default=default)


def _sse(payload: dict) -> str:
    return f"data: {_safe_json(payload)}\n\n"


async def _run_agent(agent_fn, state: dict) -> dict:
    """Run a sync agent function in a thread pool without blocking the event loop."""
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, agent_fn, state)


def _merge_state(state: dict, result: dict) -> dict:
    """
    Merge agent result into state, accumulating agent_logs instead of replacing.
    LangGraph handles this via Annotated reducer — we must do it manually here.
    """
    for k, v in result.items():
        if k == "agent_logs":
            state["agent_logs"] = state.get("agent_logs", []) + (v or [])
        else:
            state[k] = v
    return state


async def research_stream_generator(topic: str, question: str = None):
    """
    Runs agents one by one and streams updates via Server-Sent Events (SSE).
    Frontend gets real-time status after each agent completes.
    """
    state = build_initial_state(topic, question)

    agents = [
        ("search",     "Searching for papers on arXiv...",          search_node),
        ("reader",     "Reading and summarizing papers via RAG...",  reader_node),
        ("analyst",    "Analyzing gaps and key findings...",         analyst_node),
        ("experiment", "Designing a research experiment...",         experiment_node),
        ("codegen",    "Generating Python implementation...",        codegen_node),
        ("writer",     "Writing the research draft...",              writer_node),
        ("critic",     "Reviewing and scoring the draft...",         critic_node),
    ]

    yield _sse({"type": "start", "topic": topic})

    for agent_name, status_msg, agent_fn in agents:
        yield _sse({"type": "status", "agent": agent_name, "message": status_msg})

        try:
            result = await _run_agent(agent_fn, state)
            state = _merge_state(state, result)

            # Send lightweight done signal (avoid sending huge fields)
            done_payload = {"type": "agent_done", "agent": agent_name}
            if agent_name == "search":
                done_payload["paper_count"] = len(state.get("papers", []))
            elif agent_name == "critic":
                done_payload["score"] = state.get("review_score", 0)
                done_payload["needs_revision"] = state.get("needs_revision", False)

            yield _sse(done_payload)

        except Exception as e:
            logger.error(f"Agent '{agent_name}' failed: {e}", exc_info=True)
            yield _sse({"type": "error", "agent": agent_name, "error": str(e)})
            break

        # Revision loop — max 2 passes total (iteration is tracked in state)
        if agent_name == "critic" and state.get("needs_revision", False):
            yield _sse({"type": "status", "agent": "revision",
                        "message": "Revising draft based on critic feedback..."})
            try:
                result = await _run_agent(writer_node, state)
                state = _merge_state(state, result)
                yield _sse({"type": "agent_done", "agent": "writer_revision"})

                result = await _run_agent(critic_node, state)
                state = _merge_state(state, result)
                yield _sse({"type": "agent_done", "agent": "critic_revision",
                            "score": state.get("review_score", 0)})
            except Exception as e:
                logger.error(f"Revision loop failed: {e}", exc_info=True)
                yield _sse({"type": "error", "agent": "revision", "error": str(e)})

    # Final complete payload
    yield _sse({
        "type": "complete",
        "topic": state["topic"],
        "papers": state.get("papers", []),
        "search_queries": state.get("search_queries", []),
        "summaries": state.get("summaries", []),
        "literature_review": state.get("literature_review", ""),
        "gaps": state.get("gaps", []),
        "key_findings": state.get("key_findings", []),
        "contradictions": state.get("contradictions", []),
        "experiment_plan": state.get("experiment_plan", ""),
        "generated_code": state.get("generated_code", ""),
        "draft_paper": state.get("draft_paper", ""),
        "review": state.get("review", ""),
        "review_score": state.get("review_score", 0),
        "agent_logs": state.get("agent_logs", []),
    })


# ========================
# API Endpoints
# ========================

@app.get("/")
async def root():
    return {
        "name": "ResearchSynth AI",
        "version": "1.2.0",
        "status": "running",
        "endpoints": ["/research/stream", "/research/run", "/search", "/ask", "/stats"]
    }


@app.post("/research/stream")
async def research_stream(request: ResearchRequest):
    """
    Stream the research pipeline — frontend gets real-time updates.
    Uses Server-Sent Events (SSE).
    """
    logger.info(f"Stream research started: '{request.topic}'")
    return StreamingResponse(
        research_stream_generator(request.topic, request.specific_question),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


async def _run_pipeline(topic: str, question: str = None) -> dict:
    """Shared pipeline runner used by /research/run and /research/export."""
    state = build_initial_state(topic, question)
    agent_fns = [search_node, reader_node, analyst_node,
                 experiment_node, codegen_node, writer_node, critic_node]

    for agent_fn in agent_fns:
        try:
            result = await _run_agent(agent_fn, state)
            state = _merge_state(state, result)
        except Exception as e:
            logger.error(f"Pipeline agent failed: {e}", exc_info=True)
            state["error"] = str(e)
            break

    if state.get("needs_revision", False):
        try:
            result = await _run_agent(writer_node, state)
            state = _merge_state(state, result)
            result = await _run_agent(critic_node, state)
            state = _merge_state(state, result)
        except Exception as e:
            logger.error(f"Revision loop failed: {e}", exc_info=True)

    return state


@app.post("/research/run")
async def research_run(request: ResearchRequest):
    """Run the complete pipeline and return final result (no streaming)."""
    logger.info(f"Blocking research started: '{request.topic}'")
    return await _run_pipeline(request.topic, request.specific_question)


@app.post("/search")
async def quick_search(request: QuickSearchRequest):
    """Quick arXiv search without full pipeline."""
    papers = search_arxiv(request.query, request.max_results)
    return {"query": request.query, "count": len(papers), "papers": papers}


@app.post("/ask")
async def ask_knowledge_base(request: AskRequest):
    """Ask a question to the RAG knowledge base."""
    results = query_knowledge_base(request.question)
    return {"question": request.question, "results": results}


@app.get("/stats")
async def get_stats():
    """Get knowledge base statistics."""
    return get_knowledge_base_stats()


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "ResearchSynth AI"}


# ========================
# MCP Integration Endpoints
# ========================

@app.get("/mcp/tools")
async def list_mcp_tools():
    """List all available MCP tools."""
    tools = [
        {"name": "search_arxiv", "description": "Search arXiv for papers"},
        {"name": "fetch_paper", "description": "Fetch paper by arXiv ID"},
        {"name": "store_papers", "description": "Store papers in RAG knowledge base"},
        {"name": "query_knowledge_base", "description": "Semantic search over stored papers"},
        {"name": "get_stats", "description": "Knowledge base statistics"},
    ]
    return {"tools": tools}


# ========================
# Export Endpoint
# ========================

@app.post("/research/export")
async def export_results(request: ResearchRequest):
    """
    Run the pipeline and return results as a structured JSON export.
    Suitable for saving to disk or feeding into downstream tools.
    """
    logger.info(f"Export research requested: '{request.topic}'")
    state = await _run_pipeline(request.topic, request.specific_question)

    export = {
        "metadata": {
            "topic": state["topic"],
            "papers_found": len(state.get("papers", [])),
            "quality_score": state.get("review_score", 0),
            "revision_triggered": state.get("iteration", 0) > 0,
            "error": state.get("error"),
        },
        "papers": state.get("papers", []),
        "literature_review": state.get("literature_review", ""),
        "gaps": state.get("gaps", []),
        "key_findings": state.get("key_findings", []),
        "contradictions": state.get("contradictions", []),
        "experiment_plan": state.get("experiment_plan", ""),
        "generated_code": state.get("generated_code", ""),
        "draft_paper": state.get("draft_paper", ""),
        "critic_review": state.get("review", ""),
    }

    return JSONResponse(
        content=export,
        headers={"Content-Disposition": 'attachment; filename="research_export.json"'},
    )


if __name__ == "__main__":
    logger.info("ResearchSynth AI — API Server Starting...")
    uvicorn.run(app, host="0.0.0.0", port=8000)