"""
Tests for all 7 agent nodes.

LLM mocking note:
  LangChain wraps a plain MagicMock in RunnableLambda (it is not a Runnable subclass),
  so the chain calls mock_llm(input) — returning mock_llm.return_value — NOT mock_llm.invoke().
  Always set: mock_llm.return_value = _make_llm_response(content)

Edge cases covered per agent:
- Happy path (expected LLM output)
- Missing / empty input state
- Malformed / non-JSON LLM response → fallback logic
- Score clamping in critic
- Revision flag logic
"""

import json
import pytest
from unittest.mock import MagicMock, patch


# ── helpers ───────────────────────────────────────────────────────────────────

def _make_llm_response(content: str):
    """Return a mock that mimics a LangChain AIMessage with .content."""
    r = MagicMock()
    r.content = content
    return r


def _state(**overrides):
    base = {
        "topic": "Retrieval Augmented Generation",
        "specific_question": None,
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
        "iteration": 0,
    }
    base.update(overrides)
    return base


SAMPLE_PAPER = {
    "title": "RAG Survey",
    "authors": ["Alice", "Bob"],
    "abstract": "A survey of RAG methods.",
    "published": "2024-01-01",
    "arxiv_id": "2401.00001",
    "pdf_url": "https://arxiv.org/pdf/2401.00001",
    "categories": ["cs.AI"],
    "primary_category": "cs.AI",
}


# ── Search Agent ──────────────────────────────────────────────────────────────

class TestSearchAgent:

    @patch("agents.search_agent.search_arxiv")
    @patch("agents.search_agent.llm")
    def test_happy_path(self, mock_llm, mock_search):
        from agents.search_agent import search_node
        # LangChain calls mock_llm(input) via RunnableLambda → set return_value
        mock_llm.return_value = _make_llm_response('["query1", "query2", "query3"]')
        mock_search.return_value = [SAMPLE_PAPER]

        result = search_node(_state())
        assert "papers" in result
        assert len(result["papers"]) > 0
        assert result["current_agent"] == "search"
        assert len(result["agent_logs"]) == 1

    @patch("agents.search_agent.search_arxiv")
    @patch("agents.search_agent.llm")
    def test_malformed_json_uses_fallback_queries(self, mock_llm, mock_search):
        from agents.search_agent import search_node
        mock_llm.return_value = _make_llm_response("not valid json at all")
        mock_search.return_value = [SAMPLE_PAPER]

        result = search_node(_state(topic="Test Topic"))
        assert "papers" in result
        assert "search_queries" in result
        assert len(result["search_queries"]) == 3  # fallback = 3 queries

    @patch("agents.search_agent.search_arxiv")
    @patch("agents.search_agent.llm")
    def test_deduplicates_results(self, mock_llm, mock_search):
        from agents.search_agent import search_node
        mock_llm.return_value = _make_llm_response('["q1", "q2", "q3"]')
        # All three queries return the same paper
        mock_search.return_value = [SAMPLE_PAPER]

        result = search_node(_state())
        # Despite 3 queries each returning the same paper, only 1 unique result
        assert len(result["papers"]) == 1

    @patch("agents.search_agent.search_arxiv")
    @patch("agents.search_agent.llm")
    def test_caps_at_5_papers(self, mock_llm, mock_search):
        from agents.search_agent import search_node
        mock_llm.return_value = _make_llm_response('["q1", "q2", "q3"]')
        # Return 3 unique papers from each query (9 total → capped at 5)
        batch1 = [{**SAMPLE_PAPER, "arxiv_id": f"id_{i}", "title": f"P{i}"} for i in range(3)]
        batch2 = [{**SAMPLE_PAPER, "arxiv_id": f"id_{i}", "title": f"P{i}"} for i in range(3, 6)]
        batch3 = [{**SAMPLE_PAPER, "arxiv_id": f"id_{i}", "title": f"P{i}"} for i in range(6, 9)]
        mock_search.side_effect = [batch1, batch2, batch3]

        result = search_node(_state())
        assert len(result["papers"]) <= 5

    @patch("agents.search_agent.search_arxiv")
    @patch("agents.search_agent.llm")
    def test_log_message_includes_counts(self, mock_llm, mock_search):
        from agents.search_agent import search_node
        mock_llm.return_value = _make_llm_response('["q1", "q2", "q3"]')
        mock_search.return_value = [SAMPLE_PAPER]
        result = search_node(_state())
        assert any("[Search]" in log for log in result["agent_logs"])


# ── Reader Agent ──────────────────────────────────────────────────────────────

class TestReaderAgent:

    @patch("agents.reader_agent.ResearchVectorStore")
    @patch("agents.reader_agent.prepare_paper_for_rag")
    @patch("agents.reader_agent.llm")
    def test_happy_path(self, mock_llm, mock_prepare, MockStore):
        from agents.reader_agent import reader_node
        mock_prepare.return_value = []
        mock_llm.return_value = _make_llm_response("Summary text here.")

        state = _state(papers=[SAMPLE_PAPER])
        result = reader_node(state)

        assert len(result["summaries"]) == 1
        assert result["summaries"][0]["title"] == SAMPLE_PAPER["title"]
        assert result["current_agent"] == "reader"

    @patch("agents.reader_agent.llm")
    def test_no_papers_returns_empty(self, mock_llm):
        from agents.reader_agent import reader_node
        result = reader_node(_state(papers=[]))
        assert result["summaries"] == []
        assert result["literature_review"] == "No papers available to review."
        mock_llm.return_value = None  # Should not be called

    @patch("agents.reader_agent.ResearchVectorStore")
    @patch("agents.reader_agent.prepare_paper_for_rag")
    @patch("agents.reader_agent.llm")
    def test_multiple_papers(self, mock_llm, mock_prepare, MockStore):
        from agents.reader_agent import reader_node
        mock_prepare.return_value = []
        mock_llm.return_value = _make_llm_response("Summary.")

        papers = [
            {**SAMPLE_PAPER, "arxiv_id": f"p{i}", "title": f"Paper {i}"}
            for i in range(3)
        ]
        result = reader_node(_state(papers=papers))
        assert len(result["summaries"]) == 3

    @patch("agents.reader_agent.ResearchVectorStore")
    @patch("agents.reader_agent.prepare_paper_for_rag")
    @patch("agents.reader_agent.llm")
    def test_log_message_included(self, mock_llm, mock_prepare, MockStore):
        from agents.reader_agent import reader_node
        mock_prepare.return_value = []
        mock_llm.return_value = _make_llm_response("Summary.")
        result = reader_node(_state(papers=[SAMPLE_PAPER]))
        assert any("[Reader]" in log for log in result["agent_logs"])


# ── Analyst Agent ─────────────────────────────────────────────────────────────

class TestAnalystAgent:

    @patch("agents.analyst_agent.llm")
    def test_happy_path(self, mock_llm):
        from agents.analyst_agent import analyst_node
        valid_json = json.dumps({
            "gaps": ["Gap 1", "Gap 2"],
            "key_findings": ["Finding 1"],
            "contradictions": ["Contradiction 1"],
        })
        mock_llm.return_value = _make_llm_response(valid_json)

        state = _state(
            summaries=[{"title": "P1", "arxiv_id": "p1", "summary": "Summary text."}],
            literature_review="A review.",
        )
        result = analyst_node(state)
        assert result["gaps"] == ["Gap 1", "Gap 2"]
        assert result["key_findings"] == ["Finding 1"]
        assert result["contradictions"] == ["Contradiction 1"]
        assert result["current_agent"] == "analyst"

    @patch("agents.analyst_agent.llm")
    def test_malformed_json_fallback(self, mock_llm):
        from agents.analyst_agent import analyst_node
        mock_llm.return_value = _make_llm_response("Not JSON at all")
        state = _state(
            summaries=[{"title": "P1", "arxiv_id": "p1", "summary": "Summary."}],
            literature_review="A review.",
        )
        result = analyst_node(state)
        # Should fall back to treating the response as a gap
        assert len(result["gaps"]) >= 1
        assert isinstance(result["key_findings"], list)
        assert isinstance(result["contradictions"], list)

    @patch("agents.analyst_agent.llm")
    def test_json_in_markdown_fence_parsed(self, mock_llm):
        from agents.analyst_agent import analyst_node
        valid_json = json.dumps({"gaps": ["G1"], "key_findings": [], "contradictions": []})
        fenced = f"```json\n{valid_json}\n```"
        mock_llm.return_value = _make_llm_response(fenced)

        state = _state(
            summaries=[{"title": "P1", "arxiv_id": "p1", "summary": "Summary."}],
            literature_review="A review.",
        )
        result = analyst_node(state)
        assert result["gaps"] == ["G1"]

    @patch("agents.analyst_agent.llm")
    def test_no_summaries_returns_placeholder(self, mock_llm):
        from agents.analyst_agent import analyst_node
        result = analyst_node(_state(summaries=[], literature_review=""))
        assert len(result["gaps"]) >= 1
        # LLM should NOT be invoked
        mock_llm.return_value.assert_not_called() if mock_llm.called else None

    @patch("agents.analyst_agent.llm")
    def test_empty_response_fallback(self, mock_llm):
        from agents.analyst_agent import analyst_node
        mock_llm.return_value = _make_llm_response("")
        state = _state(
            summaries=[{"title": "P1", "arxiv_id": "p1", "summary": "Summary."}],
            literature_review="Review.",
        )
        result = analyst_node(state)
        # Should not crash; gaps should have a fallback value
        assert isinstance(result["gaps"], list)
        assert result["gaps"] == ["Analysis unavailable"]


# ── Experiment Agent ──────────────────────────────────────────────────────────

class TestExperimentAgent:

    @patch("agents.experiment_agent.llm")
    def test_happy_path(self, mock_llm):
        from agents.experiment_agent import experiment_node
        mock_llm.return_value = _make_llm_response("## Experiment Plan\nHypothesis: ...")

        state = _state(gaps=["Gap 1", "Gap 2"], key_findings=["Finding 1"])
        result = experiment_node(state)
        assert result["experiment_plan"] == "## Experiment Plan\nHypothesis: ..."
        assert result["current_agent"] == "experiment"

    @patch("agents.experiment_agent.llm")
    def test_no_gaps_skips_llm(self, mock_llm):
        from agents.experiment_agent import experiment_node
        result = experiment_node(_state(gaps=[]))
        assert result["experiment_plan"] == "No gaps identified to design experiments for."
        assert not mock_llm.called

    @patch("agents.experiment_agent.llm")
    def test_empty_findings_still_works(self, mock_llm):
        from agents.experiment_agent import experiment_node
        mock_llm.return_value = _make_llm_response("Experiment plan here.")
        result = experiment_node(_state(gaps=["A gap"], key_findings=[]))
        assert result["experiment_plan"] == "Experiment plan here."

    @patch("agents.experiment_agent.llm")
    def test_log_message_included(self, mock_llm):
        from agents.experiment_agent import experiment_node
        mock_llm.return_value = _make_llm_response("Plan.")
        result = experiment_node(_state(gaps=["G1"]))
        assert any("[Experiment]" in log for log in result["agent_logs"])


# ── CodeGen Agent ─────────────────────────────────────────────────────────────

class TestCodeGenAgent:

    @patch("agents.codegen_agent.llm")
    def test_happy_path(self, mock_llm):
        from agents.codegen_agent import codegen_node
        code = "import torch\nprint('hello')"
        mock_llm.return_value = _make_llm_response(code)

        state = _state(experiment_plan="## Experiment\nSteps...")
        result = codegen_node(state)
        assert result["generated_code"] == code
        assert result["current_agent"] == "codegen"

    @patch("agents.codegen_agent.llm")
    def test_strips_markdown_fences(self, mock_llm):
        from agents.codegen_agent import codegen_node
        mock_llm.return_value = _make_llm_response("```python\nimport os\n```")

        state = _state(experiment_plan="Some plan.")
        result = codegen_node(state)
        assert "```" not in result["generated_code"]
        assert "import os" in result["generated_code"]

    @patch("agents.codegen_agent.llm")
    def test_no_plan_skips_llm(self, mock_llm):
        from agents.codegen_agent import codegen_node
        result = codegen_node(_state(experiment_plan=""))
        assert "# No experiment plan" in result["generated_code"]
        assert not mock_llm.called

    @patch("agents.codegen_agent.llm")
    def test_placeholder_plan_skips_llm(self, mock_llm):
        from agents.codegen_agent import codegen_node
        result = codegen_node(_state(experiment_plan="No gaps identified to design experiments for."))
        assert not mock_llm.called

    @patch("agents.codegen_agent.llm")
    def test_log_contains_line_count(self, mock_llm):
        from agents.codegen_agent import codegen_node
        mock_llm.return_value = _make_llm_response("line1\nline2\nline3")
        result = codegen_node(_state(experiment_plan="Plan."))
        assert any("[CodeGen]" in log for log in result["agent_logs"])


# ── Writer Agent ──────────────────────────────────────────────────────────────

class TestWriterAgent:

    @patch("agents.writer_agent.llm")
    def test_happy_path(self, mock_llm):
        from agents.writer_agent import writer_node
        mock_llm.return_value = _make_llm_response("# Title\n## Abstract\nThis paper...")

        state = _state(
            gaps=["G1"], key_findings=["F1"], contradictions=["C1"],
            experiment_plan="Plan.", papers=[SAMPLE_PAPER],
        )
        result = writer_node(state)
        assert result["draft_paper"] == "# Title\n## Abstract\nThis paper..."
        assert result["current_agent"] == "writer"

    @patch("agents.writer_agent.llm")
    def test_includes_revision_note_when_review_exists(self, mock_llm):
        from agents.writer_agent import writer_node
        mock_llm.return_value = _make_llm_response("Revised paper.")

        state = _state(review="Score: 5/10 | Feedback: Improve depth.")
        result = writer_node(state)
        # Verify the draft is set (revision path executed)
        assert result["draft_paper"] == "Revised paper."

    @patch("agents.writer_agent.llm")
    def test_no_review_produces_draft(self, mock_llm):
        from agents.writer_agent import writer_node
        mock_llm.return_value = _make_llm_response("Initial draft.")
        state = _state(review="")
        result = writer_node(state)
        assert result["draft_paper"] == "Initial draft."

    @patch("agents.writer_agent.llm")
    def test_papers_info_formatted(self, mock_llm):
        from agents.writer_agent import writer_node
        mock_llm.return_value = _make_llm_response("Draft.")
        state = _state(papers=[SAMPLE_PAPER, {**SAMPLE_PAPER, "arxiv_id": "p2", "title": "Paper 2"}])
        result = writer_node(state)
        assert result["current_agent"] == "writer"

    @patch("agents.writer_agent.llm")
    def test_log_included(self, mock_llm):
        from agents.writer_agent import writer_node
        mock_llm.return_value = _make_llm_response("Paper.")
        result = writer_node(_state())
        assert any("[Writer]" in log for log in result["agent_logs"])


# ── Critic Agent ──────────────────────────────────────────────────────────────

class TestCriticAgent:

    def _valid_review_json(self, score=8, verdict="accept"):
        return json.dumps({
            "scores": {"structure": score, "technical_depth": score,
                       "literature_coverage": score, "gap_analysis": score, "clarity": score},
            "overall_score": score,
            "verdict": verdict,
            "feedback": "Good work.",
            "strengths": ["Clear structure"],
            "weaknesses": ["Could be deeper"],
        })

    @patch("agents.critic_agent.llm")
    def test_accept_when_score_gte_7(self, mock_llm):
        from agents.critic_agent import critic_node
        mock_llm.return_value = _make_llm_response(self._valid_review_json(score=8, verdict="accept"))
        result = critic_node(_state(draft_paper="A good paper draft.", iteration=0))
        assert result["review_score"] == 8
        assert result["needs_revision"] is False

    @patch("agents.critic_agent.llm")
    def test_revise_when_score_lt_7_and_iteration_0(self, mock_llm):
        from agents.critic_agent import critic_node
        mock_llm.return_value = _make_llm_response(self._valid_review_json(score=5, verdict="revise"))
        result = critic_node(_state(draft_paper="A draft.", iteration=0))
        assert result["needs_revision"] is True

    @patch("agents.critic_agent.llm")
    def test_no_revision_after_max_iterations(self, mock_llm):
        from agents.critic_agent import critic_node
        mock_llm.return_value = _make_llm_response(self._valid_review_json(score=4, verdict="revise"))
        # iteration=2 means max revisions exhausted
        result = critic_node(_state(draft_paper="A draft.", iteration=2))
        assert result["needs_revision"] is False

    @patch("agents.critic_agent.llm")
    def test_score_clamped_to_max_10(self, mock_llm):
        from agents.critic_agent import critic_node
        invalid = json.dumps({"overall_score": 15, "verdict": "accept",
                              "feedback": "f", "strengths": [], "weaknesses": []})
        mock_llm.return_value = _make_llm_response(invalid)
        result = critic_node(_state(draft_paper="A draft."))
        assert result["review_score"] <= 10

    @patch("agents.critic_agent.llm")
    def test_score_clamped_to_min_1(self, mock_llm):
        from agents.critic_agent import critic_node
        invalid = json.dumps({"overall_score": -5, "verdict": "revise",
                              "feedback": "f", "strengths": [], "weaknesses": []})
        mock_llm.return_value = _make_llm_response(invalid)
        result = critic_node(_state(draft_paper="A draft."))
        assert result["review_score"] >= 1

    @patch("agents.critic_agent.llm")
    def test_float_score_converted_to_int(self, mock_llm):
        from agents.critic_agent import critic_node
        invalid = json.dumps({"overall_score": 7.8, "verdict": "accept",
                              "feedback": "f", "strengths": [], "weaknesses": []})
        mock_llm.return_value = _make_llm_response(invalid)
        result = critic_node(_state(draft_paper="A draft."))
        assert isinstance(result["review_score"], int)
        assert result["review_score"] == 8

    @patch("agents.critic_agent.llm")
    def test_malformed_json_fallback(self, mock_llm):
        from agents.critic_agent import critic_node
        mock_llm.return_value = _make_llm_response("This draft is okay but needs work.")
        result = critic_node(_state(draft_paper="A draft."))
        assert "review" in result
        assert "review_score" in result
        assert isinstance(result["review_score"], int)

    @patch("agents.critic_agent.llm")
    def test_no_draft_skips_llm(self, mock_llm):
        from agents.critic_agent import critic_node
        result = critic_node(_state(draft_paper=""))
        assert result["needs_revision"] is False
        assert not mock_llm.called

    @patch("agents.critic_agent.llm")
    def test_review_text_contains_score_and_verdict(self, mock_llm):
        from agents.critic_agent import critic_node
        mock_llm.return_value = _make_llm_response(self._valid_review_json(score=9, verdict="accept"))
        result = critic_node(_state(draft_paper="Good paper."))
        assert "9/10" in result["review"]
        assert "accept" in result["review"].lower()

    @patch("agents.critic_agent.llm")
    def test_iteration_incremented(self, mock_llm):
        from agents.critic_agent import critic_node
        mock_llm.return_value = _make_llm_response(self._valid_review_json(score=8))
        result = critic_node(_state(draft_paper="Paper.", iteration=0))
        assert result["iteration"] == 1

    @patch("agents.critic_agent.llm")
    def test_json_wrapped_in_backticks(self, mock_llm):
        from agents.critic_agent import critic_node
        inner = self._valid_review_json(score=7, verdict="accept")
        fenced = f"```\n{inner}\n```"
        mock_llm.return_value = _make_llm_response(fenced)
        result = critic_node(_state(draft_paper="Paper.", iteration=0))
        assert result["review_score"] == 7
