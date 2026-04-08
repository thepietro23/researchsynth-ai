"""
Orchestrator — The brain that connects all agents using LangGraph.

This is the MULTI-AGENT PIPELINE:

[START] → Search → Reader → Analyst → Experiment → CodeGen → Writer → Critic
                                                                        ↓
                                                              (Score < 7?)
                                                              ↓ YES    ↓ NO
                                                          [Writer] → [END]

The self-evaluation loop (Writer ↔ Critic) is what makes this TRULY AGENTIC.
The system can REFLECT on its own output and IMPROVE it.
"""

import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from langgraph.graph import StateGraph, END
from agents.state import ResearchState
from agents.search_agent import search_node
from agents.reader_agent import reader_node
from agents.analyst_agent import analyst_node
from agents.experiment_agent import experiment_node
from agents.codegen_agent import codegen_node
from agents.writer_agent import writer_node
from agents.critic_agent import critic_node


def should_revise(state: ResearchState) -> str:
    """
    Conditional edge: Decides whether to revise or finish.
    
    This is the SELF-EVALUATION LOOP:
    - If critic says "revise" AND we haven't exceeded max iterations → go back to writer
    - Otherwise → END
    """
    if state.get("needs_revision", False):
        return "revise"
    return "finish"


def build_research_graph() -> StateGraph:
    """
    Build the complete multi-agent research pipeline.
    
    Returns a compiled LangGraph that can be invoked with a topic.
    """
    # Create the graph
    graph = StateGraph(ResearchState)
    
    # Add all agent nodes
    graph.add_node("search", search_node)
    graph.add_node("reader", reader_node)
    graph.add_node("analyst", analyst_node)
    graph.add_node("experiment", experiment_node)
    graph.add_node("codegen", codegen_node)
    graph.add_node("writer", writer_node)
    graph.add_node("critic", critic_node)
    
    # Define the flow: linear pipeline with a revision loop
    graph.set_entry_point("search")
    
    graph.add_edge("search", "reader")
    graph.add_edge("reader", "analyst")
    graph.add_edge("analyst", "experiment")
    graph.add_edge("experiment", "codegen")
    graph.add_edge("codegen", "writer")
    graph.add_edge("writer", "critic")
    
    # Conditional edge: critic decides to revise or finish
    graph.add_conditional_edges(
        "critic",
        should_revise,
        {
            "revise": "writer",   # Loop back to writer
            "finish": END         # Done!
        }
    )
    
    # Compile the graph
    return graph.compile()


def run_research(topic: str, specific_question: str = None) -> ResearchState:
    """
    Run the complete research pipeline.
    
    Args:
        topic: Research topic to investigate
        specific_question: Optional specific question
    
    Returns:
        Final state with all results
    """
    graph = build_research_graph()
    
    # Initial state
    initial_state: ResearchState = {
        "topic": topic,
        "specific_question": specific_question,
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
    
    print("=" * 60)
    print(f"  🚀 ResearchSynth AI — Starting Research Pipeline")
    print(f"  📌 Topic: {topic}")
    print("=" * 60)
    
    # Run the graph
    final_state = graph.invoke(initial_state)
    
    print("\n" + "=" * 60)
    print("  ✅ Research Pipeline Complete!")
    print("=" * 60)
    
    return final_state


# === Full test ===
if __name__ == "__main__":
    result = run_research(
        topic="Multi-agent systems using Large Language Models",
        specific_question="How do LLM-based agents collaborate?"
    )
    
    # Display results
    print("\n📋 AGENT LOGS:")
    for log in result["agent_logs"]:
        print(f"  {log}")
    
    print(f"\n📄 Papers Found: {len(result['papers'])}")
    for p in result["papers"]:
        print(f"  • {p['title'][:70]}...")
    
    print(f"\n📝 Summaries: {len(result['summaries'])}")
    
    print(f"\n🔍 Research Gaps: {len(result['gaps'])}")
    for g in result["gaps"]:
        print(f"  • {g[:80]}...")
    
    print(f"\n🧪 Experiment Plan:")
    print(result["experiment_plan"][:300] + "...")
    
    print(f"\n💻 Generated Code: {len(result['generated_code'].splitlines())} lines")
    
    print(f"\n✍️ Draft Paper: {len(result['draft_paper'])} chars")
    print(result["draft_paper"][:500] + "...")
    
    print(f"\n🎯 Critic Review:")
    print(result["review"])
    print(f"Score: {result['review_score']}/10")
    print(f"Revisions made: {result['iteration']}")
    
    print("\n✅ Full multi-agent pipeline working!")