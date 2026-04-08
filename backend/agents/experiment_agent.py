"""
Experiment Designer Agent — Designs experiments to address research gaps.

Role: Takes identified gaps from Analyst Agent and:
1. Picks the most promising gap
2. Designs a concrete experiment to address it
3. Specifies methodology, dataset, metrics, baselines

Think of it as a PI (Principal Investigator) planning the next study.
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

experiment_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a senior AI research scientist designing experiments.

Given research gaps, design a CONCRETE experiment plan.

Structure your response EXACTLY like this:

## Experiment Title
[Clear, descriptive title]

## Research Question
[Specific question this experiment answers]

## Hypothesis
[What you expect to find]

## Methodology
- **Approach**: [What technique/model/method you'll use]
- **Dataset**: [Specific dataset with name and size]
- **Baseline Models**: [What you'll compare against]
- **Evaluation Metrics**: [Specific metrics like accuracy, F1, BLEU, etc.]

## Experiment Steps
1. [Step 1]
2. [Step 2]
3. [Step 3]
4. [Step 4]
5. [Step 5]

## Expected Outcome
[What results would validate the hypothesis]

## Limitations
[Known limitations of this experiment design]

Be SPECIFIC — use real dataset names, real model names, real metrics."""),
    ("human", """Topic: {topic}

Research Gaps Found:
{gaps_text}

Key Findings from Literature:
{findings_text}

Design an experiment to address the most promising gap.""")
])


def experiment_node(state: ResearchState) -> dict:
    """
    LangGraph Node: Experiment Designer Agent
    
    Input: state['gaps'], state['key_findings']
    Output: Updates state with 'experiment_plan'
    """
    topic = state["topic"]
    gaps = state.get("gaps", [])
    findings = state.get("key_findings", [])
    
    if not gaps:
        return {
            "experiment_plan": "No gaps identified to design experiments for.",
            "current_agent": "experiment",
            "agent_logs": ["🧪 Experiment Agent: No gaps to work with"]
        }
    
    gaps_text = "\n".join(f"- {g}" for g in gaps)
    findings_text = "\n".join(f"- {f}" for f in findings) if findings else "No specific findings."
    
    chain = experiment_prompt | llm
    response = chain.invoke({
        "topic": topic,
        "gaps_text": gaps_text,
        "findings_text": findings_text
    })
    
    log = f"🧪 Experiment Agent: Designed experiment based on {len(gaps)} gaps"
    
    return {
        "experiment_plan": response.content,
        "current_agent": "experiment",
        "agent_logs": [log]
    }