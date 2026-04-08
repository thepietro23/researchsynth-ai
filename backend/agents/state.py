"""
Agent State — Shared memory between all agents.

In LangGraph, ALL agents read from and write to this shared state.
Think of it as a whiteboard in a meeting room — everyone can see it,
everyone can write on it.

Each field represents a piece of information that flows through the pipeline.
"""

from typing import TypedDict, Annotated
from typing import Optional
import operator


class ResearchState(TypedDict):
    """
    The shared state for the multi-agent research pipeline.
    
    Flow:
    User gives topic → Search Agent fills 'papers' →
    Reader Agent fills 'summaries' → Analyst fills 'gaps' →
    Experiment Agent fills 'experiments' → Code Agent fills 'code' →
    Writer Agent fills 'draft' → Critic Agent fills 'review' →
    If review says "needs improvement" → back to Writer
    """
    
    # === INPUT ===
    topic: str                          # User's research topic
    specific_question: Optional[str]    # Optional specific question
    
    # === SEARCH AGENT OUTPUT ===
    papers: list[dict]                  # Papers found from arXiv
    search_queries: list[str]           # Queries the search agent used
    
    # === READER AGENT OUTPUT ===
    summaries: list[dict]               # Per-paper summaries
    literature_review: str              # Combined literature review
    
    # === ANALYST AGENT OUTPUT ===
    gaps: list[str]                     # Identified research gaps
    key_findings: list[str]             # Key findings across papers
    contradictions: list[str]           # Contradictions between papers
    
    # === EXPERIMENT AGENT OUTPUT ===
    experiment_plan: str                # Proposed experiment design
    
    # === CODE AGENT OUTPUT ===
    generated_code: str                 # Python code for experiment
    
    # === WRITER AGENT OUTPUT ===
    draft_paper: str                    # Generated research draft
    
    # === CRITIC AGENT OUTPUT ===
    review: str                         # Critic's review
    review_score: int                   # Quality score 1-10
    needs_revision: bool                # Whether to loop back
    
    # === SYSTEM ===
    current_agent: str                  # Which agent is active
    agent_logs: Annotated[list[str], operator.add]  # Log of all agent actions
    error: Optional[str]                # Any error messages
    iteration: int                      # Revision loop counter