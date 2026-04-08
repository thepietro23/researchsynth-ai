"""
Critic Agent — Reviews and evaluates the generated draft.

Role: This is the SELF-EVALUATION loop:
1. Reviews the draft paper for quality
2. Scores it on multiple criteria
3. Decides if revision is needed
4. Provides specific feedback for improvement

This is what makes the system AGENTIC — it can self-correct!

Think of it as a peer reviewer who decides: "publish" or "revise and resubmit".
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
    temperature=0.3
)

critic_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a strict academic peer reviewer. Evaluate this research paper draft.

Score each criterion from 1-10:
1. **Structure**: Are all sections present and well-organized?
2. **Technical Depth**: Is the methodology described clearly?
3. **Literature Coverage**: Are papers properly cited and discussed?
4. **Gap Analysis**: Are gaps clearly identified and justified?
5. **Clarity**: Is the writing clear and academic?

Respond with ONLY this JSON (no markdown, no backticks):
{{
    "scores": {{
        "structure": 8,
        "technical_depth": 7,
        "literature_coverage": 8,
        "gap_analysis": 7,
        "clarity": 8
    }},
    "overall_score": 7,
    "verdict": "accept",
    "feedback": "Specific feedback for improvement...",
    "strengths": ["Strength 1", "Strength 2"],
    "weaknesses": ["Weakness 1", "Weakness 2"]
}}

Verdict must be one of: "accept" (score >= 7) or "revise" (score < 7)
Be fair but rigorous."""),
    ("human", """Research Paper Draft:

{draft_paper}

Topic: {topic}
Number of papers analyzed: {paper_count}
Iteration: {iteration}""")
])


def critic_node(state: ResearchState) -> dict:
    """
    LangGraph Node: Critic Agent
    
    Input: state['draft_paper']
    Output: Updates state with 'review', 'review_score', 'needs_revision'
    
    This is the KEY node that creates the self-evaluation loop:
    - If score >= 7: Accept → move to END
    - If score < 7: Revise → loop back to Writer Agent
    - Max 2 revisions to prevent infinite loops
    """
    draft = state.get("draft_paper", "")
    topic = state["topic"]
    papers = state.get("papers", [])
    iteration = state.get("iteration", 0)
    
    if not draft:
        return {
            "review": "No draft to review",
            "review_score": 0,
            "needs_revision": False,
            "current_agent": "critic",
            "agent_logs": ["[Critic] No draft available"]
        }
    
    chain = critic_prompt | llm
    response = chain.invoke({
        "draft_paper": draft,
        "topic": topic,
        "paper_count": len(papers),
        "iteration": iteration
    })
    
    # Parse response
    try:
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[1]
            content = content.rsplit("```", 1)[0]
        
        review_data = json.loads(content)
        score = int(round(float(review_data.get("overall_score", 5))))
        score = max(1, min(10, score))  # clamp 1–10
        verdict = review_data.get("verdict", "revise")
        feedback = review_data.get("feedback", "")
        strengths = review_data.get("strengths", [])
        weaknesses = review_data.get("weaknesses", [])
        
        review_text = f"Score: {score}/10 | Verdict: {verdict}\n"
        review_text += f"Feedback: {feedback}\n"
        review_text += f"Strengths: {', '.join(strengths)}\n"
        review_text += f"Weaknesses: {', '.join(weaknesses)}"
        
    except (json.JSONDecodeError, KeyError):
        score = 6
        review_text = response.content
        verdict = "revise"
    
    # Decide: revise or accept
    # Max 2 revisions to prevent infinite loop
    needs_revision = (verdict == "revise" or score < 7) and iteration < 2
    
    log = f"[Critic] Score {score}/10, Verdict: {'REVISE' if needs_revision else 'ACCEPT'}"
    
    return {
        "review": review_text,
        "review_score": score,
        "needs_revision": needs_revision,
        "iteration": iteration + 1,
        "current_agent": "critic",
        "agent_logs": [log]
    }