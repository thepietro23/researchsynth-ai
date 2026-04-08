"""
Analyst Agent — Finds gaps, contradictions, and key findings.

Role: Takes paper summaries and literature review, then:
1. Identifies research GAPS (what's missing?)
2. Finds KEY FINDINGS across papers
3. Spots CONTRADICTIONS between papers

Think of it as a senior researcher who critically evaluates the literature.
"""

import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from config import GROQ_API_KEY, GROQ_MODEL
from agents.state import ResearchState
import json


llm = ChatGroq(
    api_key=GROQ_API_KEY,
    model_name=GROQ_MODEL,
    temperature=0.4
)

analysis_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a senior research analyst with expertise in identifying 
research opportunities. Analyze the following literature review and paper summaries.

You MUST respond with ONLY a JSON object (no markdown, no backticks):
{{
    "gaps": [
        "Gap 1: Description of what's missing in current research",
        "Gap 2: ...",
        "Gap 3: ..."
    ],
    "key_findings": [
        "Finding 1: Important result found across papers",
        "Finding 2: ...",
        "Finding 3: ..."
    ],
    "contradictions": [
        "Contradiction 1: Where papers disagree or show different results",
        "Contradiction 2: ..."
    ]
}}

Rules:
- Identify 3-5 gaps (specific, actionable research opportunities)
- Identify 3-5 key findings (common themes across papers)
- Identify 1-3 contradictions (where papers disagree)
- Be specific — reference actual paper titles
- Focus on gaps that could become NEW research projects"""),
    ("human", """Topic: {topic}

Literature Review:
{literature_review}

Paper Summaries:
{summaries_text}""")
])


def analyst_node(state: ResearchState) -> dict:
    """
    LangGraph Node: Analyst Agent
    
    Input: state['summaries'], state['literature_review']
    Output: Updates state with 'gaps', 'key_findings', 'contradictions'
    """
    topic = state["topic"]
    summaries = state["summaries"]
    lit_review = state["literature_review"]
    
    if not summaries:
        return {
            "gaps": ["No papers analyzed yet"],
            "key_findings": [],
            "contradictions": [],
            "current_agent": "analyst",
            "agent_logs": ["[Analyst] No summaries to analyze"]
        }
    
    # Format summaries
    summaries_text = ""
    for i, s in enumerate(summaries, 1):
        summaries_text += f"\nPaper {i}: {s['title']}\n{s['summary']}\n"
    
    # Run analysis
    chain = analysis_prompt | llm
    response = chain.invoke({
        "topic": topic,
        "literature_review": lit_review,
        "summaries_text": summaries_text
    })
    
    # Parse JSON response
    try:
        # Clean response — remove markdown backticks if present
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[1]
            content = content.rsplit("```", 1)[0]
        
        analysis = json.loads(content)
        gaps = analysis.get("gaps", [])
        findings = analysis.get("key_findings", [])
        contradictions = analysis.get("contradictions", [])
    except (json.JSONDecodeError, KeyError, ValueError):
        # Fallback: treat entire response as a single gap entry
        gaps = [response.content[:500]] if response.content else ["Analysis unavailable"]
        findings = []
        contradictions = []
    
    log = f"[Analyst] Found {len(gaps)} gaps, {len(findings)} findings, {len(contradictions)} contradictions"
    
    return {
        "gaps": gaps,
        "key_findings": findings,
        "contradictions": contradictions,
        "current_agent": "analyst",
        "agent_logs": [log]
    }


# === Quick test ===
if __name__ == "__main__":
    print("🔬 Testing Analyst Agent...\n")
    
    # Simulate state from previous agents
    test_state: ResearchState = {
        "topic": "Retrieval Augmented Generation",
        "specific_question": None,
        "papers": [],
        "search_queries": [],
        "summaries": [
            {
                "title": "RAG for Knowledge-Intensive Tasks",
                "arxiv_id": "2005.11401",
                "summary": "Key Contribution: Combines retrieval with generation. Method: Uses DPR for retrieval, BART for generation. Results: Outperforms closed-book models. Limitations: Retrieval latency issues."
            },
            {
                "title": "Self-RAG: Learning to Retrieve and Generate",
                "arxiv_id": "2310.11511",
                "summary": "Key Contribution: LLM learns when to retrieve. Method: Reflection tokens for self-evaluation. Results: Better than standard RAG. Limitations: Requires special training."
            }
        ],
        "literature_review": "RAG systems combine retrieval with generation to reduce hallucination. Recent work focuses on when to retrieve and self-evaluation mechanisms.",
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
    
    result = analyst_node(test_state)
    
    print("🔍 GAPS:")
    for g in result["gaps"]:
        print(f"  • {g}")
    
    print("\n📌 KEY FINDINGS:")
    for f in result["key_findings"]:
        print(f"  • {f}")
    
    print("\n⚡ CONTRADICTIONS:")
    for c in result["contradictions"]:
        print(f"  • {c}")
    
    print(f"\n📝 Log: {result['agent_logs']}")
    print("\n✅ Analyst Agent working!")