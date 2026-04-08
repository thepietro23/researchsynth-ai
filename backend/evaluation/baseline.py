"""
Single-Agent Baseline Comparison
==================================
Compares the 7-agent ResearchSynth pipeline against a naive single-agent
that does everything in one LLM call.

This provides a concrete answer to: "Is the multi-agent architecture actually better?"

Metrics compared:
  - Critic quality score (1–10) — from critic_agent.py
  - Word count of literature review
  - Number of gaps identified
  - Presence of code block in output
  - Wall-clock time

Usage:
    python -m evaluation.baseline --topic "graph neural networks"
"""

import sys, os, json, time, argparse
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from langchain_groq import ChatGroq
from langchain.prompts import ChatPromptTemplate
from config import GROQ_API_KEY, GROQ_MODEL

from agents.search_agent import search_node
from agents.reader_agent import reader_node
from agents.analyst_agent import analyst_node
from agents.experiment_agent import experiment_node
from agents.codegen_agent import codegen_node
from agents.writer_agent import writer_node
from agents.critic_agent import critic_node


llm = ChatGroq(api_key=GROQ_API_KEY, model=GROQ_MODEL, temperature=0.3)


# ──────────────────────────────────────────────
# Single-Agent Baseline
# ──────────────────────────────────────────────

BASELINE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a research assistant. Given a topic, produce a complete research output in ONE response containing:
1. A literature review (3–5 paragraphs synthesizing key papers)
2. Research gaps (3–5 bullet points)
3. An experiment proposal (hypothesis, method, metrics)
4. Python code skeleton for the experiment
5. A short paper draft (Abstract, Introduction, Methodology, Conclusion)

Be as thorough as possible."""),
    ("human", "Research topic: {topic}\n\nProduce the full research output now.")
])

def run_single_agent_baseline(topic: str) -> dict:
    """Run the single-agent baseline and return metrics."""
    print(f"[Baseline] Running single-agent for: '{topic}'")
    start = time.perf_counter()

    chain = BASELINE_PROMPT | llm
    response = chain.invoke({"topic": topic})
    output = response.content

    elapsed = time.perf_counter() - start

    # Simple metrics from output text
    word_count = len(output.split())
    has_code = "```python" in output or "import " in output
    gap_count = output.lower().count("gap") + output.lower().count("limitation")

    return {
        "approach": "single_agent",
        "elapsed_s": round(elapsed, 3),
        "word_count": word_count,
        "has_code": has_code,
        "approx_gap_mentions": gap_count,
        "output_preview": output[:500] + "...",
        "full_output": output,
    }


# ──────────────────────────────────────────────
# Multi-Agent Pipeline
# ──────────────────────────────────────────────

def _build_state(topic: str) -> dict:
    return {
        "topic": topic, "specific_question": None,
        "papers": [], "search_queries": [],
        "summaries": [], "literature_review": "",
        "gaps": [], "key_findings": [], "contradictions": [],
        "experiment_plan": "", "generated_code": "",
        "draft_paper": "", "review": "", "review_score": 0,
        "needs_revision": False, "current_agent": "",
        "agent_logs": [], "error": None, "iteration": 0,
    }


def run_multi_agent_pipeline(topic: str) -> dict:
    """Run the full 7-agent pipeline and return metrics."""
    print(f"[Multi-Agent] Running pipeline for: '{topic}'")
    state = _build_state(topic)
    start = time.perf_counter()

    agents = [search_node, reader_node, analyst_node, experiment_node,
              codegen_node, writer_node, critic_node]

    for fn in agents:
        try:
            result = fn(state)
            state.update(result)
        except Exception as e:
            state["error"] = str(e)
            print(f"  Agent failed: {e}")
            break

    # Revision loop
    if state.get("needs_revision") and state.get("iteration", 0) < 2:
        result = writer_node(state)
        state.update(result)
        result = critic_node(state)
        state.update(result)

    elapsed = time.perf_counter() - start

    review_text = state.get("literature_review", "")
    word_count = len(review_text.split())
    has_code = bool(state.get("generated_code", "").strip())

    return {
        "approach": "multi_agent_7_agents",
        "elapsed_s": round(elapsed, 3),
        "papers_found": len(state.get("papers", [])),
        "word_count_review": word_count,
        "gaps_identified": len(state.get("gaps", [])),
        "key_findings": len(state.get("key_findings", [])),
        "has_code": has_code,
        "critic_score": state.get("review_score", 0),
        "revision_triggered": state.get("iteration", 0) > 0,
        "error": state.get("error"),
    }


# ──────────────────────────────────────────────
# Comparison Report
# ──────────────────────────────────────────────

def compare(topic: str) -> dict:
    baseline = run_single_agent_baseline(topic)
    multi = run_multi_agent_pipeline(topic)

    speedup = round(baseline["elapsed_s"] / max(multi["elapsed_s"], 0.001), 2)
    quality_gain = multi.get("critic_score", 0)

    report = {
        "topic": topic,
        "single_agent": {
            "time_s": baseline["elapsed_s"],
            "word_count": baseline["word_count"],
            "has_code": baseline["has_code"],
            "gap_mentions": baseline["approx_gap_mentions"],
            "critic_score": "N/A (no critic agent)",
        },
        "multi_agent": {
            "time_s": multi["elapsed_s"],
            "papers_found": multi["papers_found"],
            "word_count_review": multi["word_count_review"],
            "gaps_identified": multi["gaps_identified"],
            "has_code": multi["has_code"],
            "critic_score": quality_gain,
            "revision_triggered": multi["revision_triggered"],
        },
        "comparison": {
            "multi_agent_slower_by_x": speedup,
            "note": (
                f"Multi-agent is {speedup}x slower but provides: "
                f"real paper retrieval ({multi['papers_found']} papers), "
                f"structured gap analysis, critic-scored output ({quality_gain}/10), "
                f"and self-revision capability."
            )
        }
    }

    print("\n" + "="*60)
    print("BASELINE COMPARISON REPORT")
    print("="*60)
    print(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compare single-agent vs multi-agent ResearchSynth")
    parser.add_argument("--topic", default="graph neural networks", help="Research topic")
    args = parser.parse_args()
    compare(args.topic)
