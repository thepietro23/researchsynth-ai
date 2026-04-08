"""
Writer Agent — Generates a structured research paper draft.

Role: Takes ALL outputs from previous agents and:
1. Writes a complete research paper draft
2. Includes all standard sections
3. Cites actual papers
4. Incorporates experiment plan

Think of it as an academic writer assembling everything into a paper.
"""

import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from config import GROQ_API_KEY, GROQ_MODEL
from agents.state import ResearchState


llm = ChatGroq(
    api_key=GROQ_API_KEY,
    model_name=GROQ_MODEL,
    temperature=0.4
)

writer_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are an expert academic paper writer. Write a structured 
research paper draft using ALL the provided information.

Paper Structure:

# [Paper Title]

## Abstract
[150-200 words summarizing the entire paper]

## 1. Introduction
- Problem statement and motivation
- Why this research matters
- Brief overview of approach
- Paper contributions (bullet points)

## 2. Related Work
[Use the literature review — cite papers by title]

## 3. Research Gaps and Motivation
[Use the identified gaps and contradictions]

## 4. Proposed Methodology
[Use the experiment plan — describe the approach formally]

## 5. Experimental Setup
- Dataset description
- Baselines
- Evaluation metrics
- Implementation details

## 6. Expected Results and Discussion
[Based on experiment plan and literature findings]

## 7. Conclusion and Future Work
[Summarize contributions, acknowledge limitations, suggest future directions]

## References
[List all cited papers]

Rules:
- Academic tone throughout
- Cite papers by [Author, Year] format
- Be specific and technical
- 800-1200 words total"""),
    ("human", """Topic: {topic}

Literature Review:
{literature_review}

Research Gaps:
{gaps}

Key Findings:
{findings}

Contradictions:
{contradictions}

Experiment Plan:
{experiment_plan}

Papers Analyzed:
{papers_info}

{revision_note}

Write the complete research paper draft.""")
])


def writer_node(state: ResearchState) -> dict:
    """
    LangGraph Node: Writer Agent
    
    Input: All previous agent outputs from state
    Output: Updates state with 'draft_paper'
    """
    topic = state["topic"]
    lit_review = state.get("literature_review", "Not available")
    gaps = state.get("gaps", [])
    findings = state.get("key_findings", [])
    contradictions = state.get("contradictions", [])
    experiment = state.get("experiment_plan", "Not available")
    papers = state.get("papers", [])
    review = state.get("review", "")
    
    # Format data
    gaps_text = "\n".join(f"- {g}" for g in gaps) if gaps else "None identified"
    findings_text = "\n".join(f"- {f}" for f in findings) if findings else "None identified"
    contradictions_text = "\n".join(f"- {c}" for c in contradictions) if contradictions else "None found"
    
    papers_info = ""
    for i, p in enumerate(papers, 1):
        papers_info += f"{i}. {p['title']} ({', '.join(p['authors'][:3])}, {p['published']})\n"
    
    # If this is a revision, include critic feedback
    revision_note = ""
    if review:
        revision_note = f"\n\nCRITIC FEEDBACK (address these issues):\n{review}"
    
    chain = writer_prompt | llm
    response = chain.invoke({
        "topic": topic,
        "literature_review": lit_review,
        "gaps": gaps_text,
        "findings": findings_text,
        "contradictions": contradictions_text,
        "experiment_plan": experiment,
        "papers_info": papers_info if papers_info else "No papers available",
        "revision_note": revision_note
    })
    
    iteration = state.get("iteration", 0)
    log = f"✍️ Writer Agent: Generated draft (revision {iteration})"
    
    return {
        "draft_paper": response.content,
        "current_agent": "writer",
        "agent_logs": [log]
    }