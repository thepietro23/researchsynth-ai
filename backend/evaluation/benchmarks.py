"""
Latency Benchmarks for ResearchSynth AI
========================================
Measures wall-clock time for each agent and the full pipeline.
Reports p50 (median), p95, and p99 percentiles across N runs.

Usage:
    python -m evaluation.benchmarks --topic "attention mechanisms" --runs 3
    python -m evaluation.benchmarks --agent search --runs 5
"""

import sys, os, time, json, argparse, statistics
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from agents.search_agent import search_node
from agents.reader_agent import reader_node
from agents.analyst_agent import analyst_node
from agents.experiment_agent import experiment_node
from agents.codegen_agent import codegen_node
from agents.writer_agent import writer_node
from agents.critic_agent import critic_node


AGENTS = {
    "search":     search_node,
    "reader":     reader_node,
    "analyst":    analyst_node,
    "experiment": experiment_node,
    "codegen":    codegen_node,
    "writer":     writer_node,
    "critic":     critic_node,
}


def _build_state(topic: str) -> dict:
    return {
        "topic": topic,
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


def percentile(data: list[float], p: float) -> float:
    """Calculate the p-th percentile of a sorted list."""
    if not data:
        return 0.0
    sorted_data = sorted(data)
    k = (len(sorted_data) - 1) * p / 100
    lo, hi = int(k), min(int(k) + 1, len(sorted_data) - 1)
    return round(sorted_data[lo] + (sorted_data[hi] - sorted_data[lo]) * (k - lo), 3)


def benchmark_single_agent(agent_name: str, topic: str, runs: int) -> dict:
    """Benchmark one agent in isolation, seeding its state with prior outputs."""
    print(f"  Benchmarking {agent_name} over {runs} runs...")
    times = []
    state = _build_state(topic)

    # Seed state so downstream agents have input data
    if agent_name != "search":
        state["papers"] = [{"title": "Sample Paper", "abstract": "Sample abstract about " + topic,
                             "authors": ["A. Author"], "arxiv_id": "1234.5678", "pdf_url": ""}]
    if agent_name in ("analyst", "experiment", "codegen", "writer", "critic"):
        state["literature_review"] = f"A brief literature review about {topic}."
        state["summaries"] = [{"title": "Sample Paper", "summary": "Key contribution: X."}]
    if agent_name in ("experiment", "codegen", "writer", "critic"):
        state["gaps"] = ["Gap 1: Limited benchmark diversity"]
        state["key_findings"] = ["Finding 1: Method A outperforms B"]
        state["contradictions"] = []
    if agent_name in ("codegen", "writer", "critic"):
        state["experiment_plan"] = f"Experiment: Evaluate {topic} using standard benchmarks."
    if agent_name in ("writer", "critic"):
        state["generated_code"] = "import torch\n# placeholder code"
    if agent_name == "critic":
        state["draft_paper"] = f"# Research Paper\n## Abstract\nThis paper studies {topic}..."

    fn = AGENTS[agent_name]
    for i in range(runs):
        start = time.perf_counter()
        try:
            fn(state)
        except Exception as e:
            print(f"    Run {i+1} failed: {e}")
            continue
        elapsed = time.perf_counter() - start
        times.append(round(elapsed, 3))
        print(f"    Run {i+1}: {elapsed:.2f}s")

    if not times:
        return {"agent": agent_name, "error": "all_runs_failed"}

    return {
        "agent": agent_name,
        "runs": len(times),
        "mean_s": round(statistics.mean(times), 3),
        "min_s": min(times),
        "max_s": max(times),
        "p50_s": percentile(times, 50),
        "p95_s": percentile(times, 95),
        "p99_s": percentile(times, 99),
        "raw_times_s": times,
    }


def benchmark_full_pipeline(topic: str, runs: int) -> dict:
    """Benchmark the complete 7-agent pipeline end-to-end."""
    print(f"\n  Benchmarking full pipeline over {runs} runs...")
    pipeline_times = []
    per_agent_times: dict[str, list[float]] = {name: [] for name in AGENTS}

    for run_i in range(runs):
        print(f"  Pipeline run {run_i + 1}/{runs}...")
        state = _build_state(topic)
        pipeline_start = time.perf_counter()

        for agent_name, fn in AGENTS.items():
            start = time.perf_counter()
            try:
                result = fn(state)
                state.update(result)
            except Exception as e:
                print(f"    Agent {agent_name} failed: {e}")
                break
            elapsed = time.perf_counter() - start
            per_agent_times[agent_name].append(round(elapsed, 3))

        pipeline_elapsed = time.perf_counter() - pipeline_start
        pipeline_times.append(round(pipeline_elapsed, 3))
        print(f"    Total: {pipeline_elapsed:.2f}s")

    agent_summaries = {}
    for name, times in per_agent_times.items():
        if times:
            agent_summaries[name] = {
                "mean_s": round(statistics.mean(times), 3),
                "p50_s": percentile(times, 50),
                "p95_s": percentile(times, 95),
            }

    return {
        "pipeline": {
            "runs": len(pipeline_times),
            "mean_s": round(statistics.mean(pipeline_times), 3) if pipeline_times else 0,
            "p50_s": percentile(pipeline_times, 50),
            "p95_s": percentile(pipeline_times, 95),
            "p99_s": percentile(pipeline_times, 99),
        },
        "per_agent": agent_summaries,
    }


def run_full_benchmark(topic: str, runs: int, agent: str = None) -> dict:
    """Entry point: benchmark one agent or the full pipeline."""
    print(f"\n{'='*60}")
    print(f"ResearchSynth AI — Latency Benchmark")
    print(f"Topic: {topic}   Runs: {runs}")
    print(f"{'='*60}\n")

    if agent:
        if agent not in AGENTS:
            raise ValueError(f"Unknown agent '{agent}'. Choose from: {list(AGENTS)}")
        result = benchmark_single_agent(agent, topic, runs)
    else:
        result = benchmark_full_pipeline(topic, runs)

    print("\n" + json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Latency benchmarks for ResearchSynth AI")
    parser.add_argument("--topic", default="transformer attention mechanisms", help="Research topic")
    parser.add_argument("--runs", type=int, default=3, help="Number of benchmark runs")
    parser.add_argument("--agent", default=None, help=f"Benchmark single agent. Options: {list(AGENTS)}")
    args = parser.parse_args()

    run_full_benchmark(args.topic, args.runs, args.agent)
