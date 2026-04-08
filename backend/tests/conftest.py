"""
Shared pytest fixtures for ResearchSynth AI tests.
All LLM calls are mocked — tests run fully offline.
"""
import sys
import os
import pytest

# Ensure backend/ is on sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# ── Minimal paper fixture ─────────────────────────────────────────────────────

@pytest.fixture
def sample_paper():
    return {
        "title": "Attention Is All You Need",
        "authors": ["Ashish Vaswani", "Noam Shazeer"],
        "abstract": (
            "The dominant sequence transduction models are based on complex recurrent "
            "or convolutional neural networks. We propose a new simple network architecture, "
            "the Transformer, based solely on attention mechanisms."
        ),
        "published": "2017-06-12",
        "arxiv_id": "1706.03762",
        "pdf_url": "https://arxiv.org/pdf/1706.03762",
        "categories": ["cs.CL"],
        "primary_category": "cs.CL",
    }


@pytest.fixture
def sample_papers(sample_paper):
    return [
        sample_paper,
        {
            "title": "BERT: Pre-training of Deep Bidirectional Transformers",
            "authors": ["Jacob Devlin", "Ming-Wei Chang"],
            "abstract": "We introduce BERT, designed to pre-train deep bidirectional representations.",
            "published": "2018-10-11",
            "arxiv_id": "1810.04805",
            "pdf_url": "https://arxiv.org/pdf/1810.04805",
            "categories": ["cs.CL"],
            "primary_category": "cs.CL",
        },
    ]


@pytest.fixture
def minimal_state():
    """Minimal ResearchState with all required keys."""
    return {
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
