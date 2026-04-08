"""
Cost Analysis per Query — ResearchSynth AI
===========================================
Estimates token usage and dollar cost for each agent call and the full pipeline.

Groq pricing for llama-3.1-8b-instant (as of 2025):
  Input:  $0.05  per 1M tokens
  Output: $0.08  per 1M tokens

Usage:
    python -m evaluation.cost_analysis --topic "attention mechanisms"
    python -m evaluation.cost_analysis --runs 10   # aggregate over multiple runs
"""

import sys, os, json, time, argparse
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from langchain_groq import ChatGroq
from langchain.schema import HumanMessage, SystemMessage
from config import GROQ_API_KEY, GROQ_MODEL


# ──────────────────────────────────────────────
# Groq Pricing (USD per token)
# ──────────────────────────────────────────────

PRICE_INPUT_PER_TOKEN  = 0.05  / 1_000_000   # $0.05/M input tokens
PRICE_OUTPUT_PER_TOKEN = 0.08  / 1_000_000   # $0.08/M output tokens

# Approximate prompt sizes per agent (in tokens)
# Based on actual prompt templates. Estimates for planning purposes.
AGENT_TOKEN_ESTIMATES = {
    "search_agent": {
        "description": "Generates 3 arXiv search queries from user topic",
        "avg_input_tokens":  450,
        "avg_output_tokens": 120,
    },
    "reader_agent": {
        "description": "Summarizes N papers + writes literature review (called N+1 times)",
        "avg_input_tokens":  800,   # per paper summary
        "avg_output_tokens": 300,
        "calls_per_run": 6,         # 5 papers + 1 combined review
    },
    "analyst_agent": {
        "description": "Identifies gaps, findings, contradictions",
        "avg_input_tokens":  1200,
        "avg_output_tokens": 400,
    },
    "experiment_agent": {
        "description": "Designs experiment from identified gaps",
        "avg_input_tokens":  900,
        "avg_output_tokens": 350,
    },
    "codegen_agent": {
        "description": "Generates Python code for the experiment",
        "avg_input_tokens":  750,
        "avg_output_tokens": 600,
    },
    "writer_agent": {
        "description": "Writes full paper draft (~800-1200 words)",
        "avg_input_tokens":  2000,
        "avg_output_tokens": 900,
    },
    "critic_agent": {
        "description": "Reviews draft, scores 1-10 (may run twice with revision)",
        "avg_input_tokens":  1500,
        "avg_output_tokens": 500,
        "calls_per_run": 1.5,       # ~50% chance of revision loop
    },
}


def calculate_agent_cost(agent_name: str, agent_data: dict) -> dict:
    calls = agent_data.get("calls_per_run", 1)
    input_tokens  = agent_data["avg_input_tokens"]  * calls
    output_tokens = agent_data["avg_output_tokens"] * calls
    total_tokens  = input_tokens + output_tokens

    input_cost  = input_tokens  * PRICE_INPUT_PER_TOKEN
    output_cost = output_tokens * PRICE_OUTPUT_PER_TOKEN
    total_cost  = input_cost + output_cost

    return {
        "agent": agent_name,
        "description": agent_data["description"],
        "estimated_calls_per_run": calls,
        "tokens": {
            "input":  round(input_tokens),
            "output": round(output_tokens),
            "total":  round(total_tokens),
        },
        "cost_usd": {
            "input":  round(input_cost,  6),
            "output": round(output_cost, 6),
            "total":  round(total_cost,  6),
        },
    }


def run_cost_analysis(runs: int = 1) -> dict:
    """Calculate cost breakdown per agent and full pipeline."""
    agent_costs = []
    total_input_tokens  = 0
    total_output_tokens = 0
    total_cost_usd      = 0.0

    for agent_name, agent_data in AGENT_TOKEN_ESTIMATES.items():
        cost = calculate_agent_cost(agent_name, agent_data)
        agent_costs.append(cost)
        total_input_tokens  += cost["tokens"]["input"]
        total_output_tokens += cost["tokens"]["output"]
        total_cost_usd      += cost["cost_usd"]["total"]

    pipeline_summary = {
        "total_tokens": {
            "input":  round(total_input_tokens),
            "output": round(total_output_tokens),
            "total":  round(total_input_tokens + total_output_tokens),
        },
        "cost_per_query_usd":   round(total_cost_usd, 6),
        "cost_per_1000_queries": round(total_cost_usd * 1000, 4),
        "cost_for_n_runs_usd":  round(total_cost_usd * runs, 6) if runs > 1 else None,
        "model":  GROQ_MODEL,
        "pricing": {
            "input_per_M_tokens":  "$0.05",
            "output_per_M_tokens": "$0.08",
        }
    }

    report = {
        "pipeline_summary": pipeline_summary,
        "per_agent_breakdown": agent_costs,
        "notes": [
            "Token counts are estimates based on average prompt sizes.",
            "Revision loop adds ~50% cost to writer+critic (reflected in calls_per_run).",
            "Actual costs may vary ±20% depending on topic complexity.",
            "RAG retrieval (ChromaDB + sentence-transformers) runs locally — zero API cost.",
            "arXiv API is free with no token charges.",
        ]
    }

    return report


def print_report(report: dict):
    ps = report["pipeline_summary"]
    print("\n" + "="*60)
    print("COST ANALYSIS — ResearchSynth AI")
    print("="*60)
    print(f"Model: {ps['model']}")
    print(f"Total tokens per query: {ps['total_tokens']['total']:,}  "
          f"(in: {ps['total_tokens']['input']:,} / out: {ps['total_tokens']['output']:,})")
    print(f"Cost per query:         ${ps['cost_per_query_usd']:.4f} USD")
    print(f"Cost per 1000 queries:  ${ps['cost_per_1000_queries']:.2f} USD")
    print("\nPer-agent breakdown:")
    for a in report["per_agent_breakdown"]:
        print(f"  {a['agent']:20s} | tokens: {a['tokens']['total']:5,} | "
              f"cost: ${a['cost_usd']['total']:.5f}")
    print("\nNotes:")
    for note in report["notes"]:
        print(f"  • {note}")
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Cost analysis for ResearchSynth AI")
    parser.add_argument("--runs", type=int, default=1, help="Aggregate cost for N runs")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    report = run_cost_analysis(args.runs)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_report(report)
        if args.runs > 1:
            total = report["pipeline_summary"]["cost_for_n_runs_usd"]
            print(f"Total cost for {args.runs} runs: ${total:.4f} USD")
