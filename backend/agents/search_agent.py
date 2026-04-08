"""
Search Agent — Finds relevant research papers from arXiv.

Role: Given a research topic, this agent:
1. Generates multiple search queries (broad + specific)
2. Searches arXiv for each query
3. Deduplicates results
4. Returns the most relevant papers

Think of it as a research librarian who knows exactly what to search for.
"""

import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from config import GROQ_API_KEY, GROQ_MODEL
from mcp_server.tools.arxiv_search import search_arxiv
from agents.state import ResearchState
import json


llm = ChatGroq(
    api_key=GROQ_API_KEY,
    model_name=GROQ_MODEL,
    temperature=0.3
)

# This prompt makes the LLM generate smart search queries
query_gen_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a research search strategist. Given a research topic,
generate 3 diverse arXiv search queries to find the most relevant papers.

Rules:
1. First query: Broad (captures the general area)
2. Second query: Specific (focuses on key technique/method)
3. Third query: Related (captures adjacent important work)

Respond ONLY with a JSON array of 3 strings. No explanation.
Example: ["query1", "query2", "query3"]
"""),
    ("human", "Research topic: {topic}")
])


def search_node(state: ResearchState) -> dict:
    """
    LangGraph Node: Search Agent
    
    Input: state['topic']
    Output: Updates state with 'papers', 'search_queries', 'agent_logs'
    """
    topic = state["topic"]
    
    # Step 1: Generate smart search queries using LLM
    chain = query_gen_prompt | llm
    response = chain.invoke({"topic": topic})
    
    try:
        queries = json.loads(response.content)
    except json.JSONDecodeError:
        # Fallback: use topic directly
        queries = [topic, f"{topic} survey", f"{topic} recent advances"]
    
    # Step 2: Search arXiv for each query
    all_papers = []
    seen_ids = set()
    
    for query in queries:
        results = search_arxiv(query, max_results=3)
        for paper in results:
            pid = paper["arxiv_id"]
            if pid not in seen_ids:
                seen_ids.add(pid)
                all_papers.append(paper)
    
    # Limit to top 5 papers
    papers = all_papers[:5]
    
    log = f"🔍 Search Agent: Generated {len(queries)} queries, found {len(papers)} unique papers"
    
    return {
        "papers": papers,
        "search_queries": queries,
        "current_agent": "search",
        "agent_logs": [log]
    }


# === Quick test ===
if __name__ == "__main__":
    print("🔍 Testing Search Agent...\n")
    
    test_state: ResearchState = {
        "topic": "Multi-agent systems using large language models",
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
        "iteration": 0
    }
    
    result = search_node(test_state)
    
    print(f"📋 Queries used: {result['search_queries']}")
    print(f"📄 Papers found: {len(result['papers'])}\n")
    
    for i, p in enumerate(result["papers"], 1):
        print(f"  {i}. {p['title'][:70]}...")
    
    print(f"\n📝 Log: {result['agent_logs']}")
    print("\n✅ Search Agent working!")