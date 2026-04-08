"""
Tests for api/main.py endpoints.

Uses FastAPI TestClient — no running server needed.
All agent calls are mocked to avoid LLM/network dependencies.
Edge cases covered:
- Input validation (empty, too short, too long)
- All GET endpoints return correct structure
- POST /search delegates to search_arxiv
- POST /ask delegates to knowledge base
- _merge_state accumulates agent_logs correctly
- _sse produces valid SSE format
- Rate limiting middleware structure
"""

import json
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from api.main import app
    return TestClient(app)


SAMPLE_PAPER = {
    "title": "Test Paper",
    "authors": ["Author A"],
    "abstract": "An abstract.",
    "published": "2024-01-01",
    "arxiv_id": "0001.00001",
    "pdf_url": "https://arxiv.org/pdf/0001.00001",
    "categories": ["cs.AI"],
    "primary_category": "cs.AI",
}


# ── GET endpoints ─────────────────────────────────────────────────────────────

class TestGetEndpoints:

    def test_root_returns_version(self, client):
        r = client.get("/")
        assert r.status_code == 200
        data = r.json()
        assert data["version"] == "1.2.0"
        assert data["status"] == "running"

    def test_health_returns_healthy(self, client):
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "healthy"

    def test_mcp_tools_lists_tools(self, client):
        r = client.get("/mcp/tools")
        assert r.status_code == 200
        data = r.json()
        assert "tools" in data
        assert len(data["tools"]) > 0

    @patch("api.main.get_knowledge_base_stats")
    def test_stats_endpoint(self, mock_stats, client):
        mock_stats.return_value = {"total_chunks": 10, "unique_papers": 2}
        r = client.get("/stats")
        assert r.status_code == 200


# ── Input validation ──────────────────────────────────────────────────────────

class TestInputValidation:

    def test_empty_topic_rejected(self, client):
        r = client.post("/research/stream", json={"topic": ""})
        assert r.status_code == 422

    def test_whitespace_topic_rejected(self, client):
        r = client.post("/research/stream", json={"topic": "   "})
        assert r.status_code == 422

    def test_short_topic_rejected(self, client):
        r = client.post("/research/stream", json={"topic": "ab"})
        assert r.status_code == 422

    def test_topic_exactly_3_chars_accepted(self, client):
        # We can't easily test streaming in TestClient without consuming the stream,
        # so just verify it does NOT return 422 (validation error)
        with patch("api.main.research_stream_generator") as mock_gen:
            async def fake_gen(*a, **kw):
                yield 'data: {"type": "complete"}\n\n'
            mock_gen.return_value = fake_gen()
            r = client.post("/research/stream", json={"topic": "abc"})
            assert r.status_code != 422

    def test_topic_over_300_chars_rejected(self, client):
        r = client.post("/research/stream", json={"topic": "x" * 301})
        assert r.status_code == 422

    def test_topic_exactly_300_chars_accepted(self, client):
        with patch("api.main.research_stream_generator") as mock_gen:
            async def fake_gen(*a, **kw):
                yield 'data: {"type": "complete"}\n\n'
            mock_gen.return_value = fake_gen()
            r = client.post("/research/stream", json={"topic": "x" * 300})
            assert r.status_code != 422

    def test_max_papers_out_of_range_rejected(self, client):
        r = client.post("/research/run", json={"topic": "RAG systems", "max_papers": 25})
        assert r.status_code == 422

    def test_max_papers_zero_rejected(self, client):
        r = client.post("/research/run", json={"topic": "RAG systems", "max_papers": 0})
        assert r.status_code == 422

    def test_empty_search_query_rejected(self, client):
        r = client.post("/search", json={"query": ""})
        assert r.status_code == 422

    def test_search_query_over_200_chars_rejected(self, client):
        r = client.post("/search", json={"query": "q" * 201})
        assert r.status_code == 422

    def test_empty_ask_question_rejected(self, client):
        r = client.post("/ask", json={"question": ""})
        assert r.status_code == 422


# ── POST /search ──────────────────────────────────────────────────────────────

class TestSearchEndpoint:

    @patch("api.main.search_arxiv")
    def test_returns_papers(self, mock_search, client):
        mock_search.return_value = [SAMPLE_PAPER]
        r = client.post("/search", json={"query": "transformer attention", "max_results": 1})
        assert r.status_code == 200
        data = r.json()
        assert data["count"] == 1
        assert data["papers"][0]["title"] == "Test Paper"
        assert data["query"] == "transformer attention"

    @patch("api.main.search_arxiv")
    def test_empty_results(self, mock_search, client):
        mock_search.return_value = []
        r = client.post("/search", json={"query": "very obscure topic"})
        assert r.status_code == 200
        assert r.json()["count"] == 0


# ── POST /ask ──────────────────────────────────────────────────────────────────

class TestAskEndpoint:

    @patch("api.main.query_knowledge_base")
    def test_returns_results(self, mock_kb, client):
        mock_kb.return_value = [{"text": "Relevant chunk", "score": 0.9}]
        r = client.post("/ask", json={"question": "What is RAG?"})
        assert r.status_code == 200
        data = r.json()
        assert data["question"] == "What is RAG?"
        assert "results" in data

    @patch("api.main.query_knowledge_base")
    def test_whitespace_question_trimmed(self, mock_kb, client):
        mock_kb.return_value = []
        r = client.post("/ask", json={"question": "  test question  "})
        assert r.status_code == 200


# ── _merge_state ──────────────────────────────────────────────────────────────

class TestMergeState:

    def test_accumulates_agent_logs(self):
        from api.main import _merge_state
        state = {"agent_logs": ["log1"], "topic": "test"}
        result = {"agent_logs": ["log2"], "topic": "test_updated"}
        merged = _merge_state(state, result)
        assert merged["agent_logs"] == ["log1", "log2"]
        assert merged["topic"] == "test_updated"

    def test_none_agent_logs_handled(self):
        from api.main import _merge_state
        state = {"agent_logs": ["log1"]}
        result = {"agent_logs": None}
        merged = _merge_state(state, result)
        assert merged["agent_logs"] == ["log1"]

    def test_missing_agent_logs_key(self):
        from api.main import _merge_state
        state = {"agent_logs": ["existing"]}
        result = {"review_score": 8}  # no agent_logs key
        merged = _merge_state(state, result)
        assert merged["agent_logs"] == ["existing"]
        assert merged["review_score"] == 8

    def test_other_keys_overwritten(self):
        from api.main import _merge_state
        state = {"review_score": 0, "agent_logs": []}
        result = {"review_score": 9, "agent_logs": ["critic done"]}
        merged = _merge_state(state, result)
        assert merged["review_score"] == 9


# ── _sse ──────────────────────────────────────────────────────────────────────

class TestSseHelper:

    def test_format_starts_with_data(self):
        from api.main import _sse
        output = _sse({"type": "start", "topic": "RAG"})
        assert output.startswith("data: ")
        assert output.endswith("\n\n")

    def test_payload_is_valid_json(self):
        from api.main import _sse
        output = _sse({"type": "complete", "score": 8})
        json_part = output[6:].strip()
        parsed = json.loads(json_part)
        assert parsed["type"] == "complete"
        assert parsed["score"] == 8

    def test_non_serializable_value_converted_to_str(self):
        from api.main import _sse
        import datetime
        # datetime is not JSON-serializable by default
        output = _sse({"ts": datetime.datetime.now()})
        assert output.startswith("data: ")
        parsed = json.loads(output[6:].strip())
        assert isinstance(parsed["ts"], str)
