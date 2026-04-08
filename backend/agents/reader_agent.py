"""
Reader Agent — Reads and summarizes research papers.

Role: Takes papers from Search Agent and:
1. Stores them in the RAG knowledge base
2. Generates individual paper summaries
3. Creates a combined literature review

Think of it as a PhD student who reads all papers and writes notes.
"""

import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from config import GROQ_API_KEY, GROQ_MODEL
from rag.vector_store import ResearchVectorStore
from rag.chunking import prepare_paper_for_rag
from agents.state import ResearchState


llm = ChatGroq(
    api_key=GROQ_API_KEY,
    model_name=GROQ_MODEL,
    temperature=0.3
)

summary_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are an expert research paper reader. Summarize this paper precisely.

Provide:
- **Key Contribution**: What's new? (2 sentences)
- **Method**: How did they do it? (2 sentences)
- **Results**: What did they find? (2 sentences)
- **Limitations**: What's missing? (1 sentence)

Be specific and technical. No fluff."""),
    ("human", """Paper Title: {title}
Authors: {authors}
Published: {published}
Abstract: {abstract}""")
])

lit_review_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are an expert academic writer. Write a literature review 
that synthesizes the following paper summaries into a coherent narrative.

Structure:
1. **Introduction**: Brief overview of the research area
2. **Themes**: Group papers by common themes/approaches
3. **Comparison**: How do different approaches compare?
4. **Current State**: What's the overall state of research?

Write in academic style. Cite papers by title.
Length: 300-500 words."""),
    ("human", """Topic: {topic}

Paper summaries:
{summaries_text}""")
])


def reader_node(state: ResearchState) -> dict:
    """
    LangGraph Node: Reader Agent
    
    Input: state['papers'] (from Search Agent)
    Output: Updates state with 'summaries', 'literature_review', 'agent_logs'
    """
    papers = state["papers"]
    topic = state["topic"]
    
    if not papers:
        return {
            "summaries": [],
            "literature_review": "No papers available to review.",
            "current_agent": "reader",
            "agent_logs": ["📖 Reader Agent: No papers to read"]
        }
    
    # Step 1: Store papers in RAG knowledge base
    store = ResearchVectorStore()
    for paper in papers:
        chunks = prepare_paper_for_rag(paper)
        store.add_paper_chunks(chunks)
    
    # Step 2: Generate individual summaries
    summaries = []
    summary_chain = summary_prompt | llm
    
    for paper in papers:
        response = summary_chain.invoke({
            "title": paper["title"],
            "authors": ", ".join(paper["authors"][:5]),
            "published": paper["published"],
            "abstract": paper["abstract"]
        })
        
        summaries.append({
            "title": paper["title"],
            "arxiv_id": paper["arxiv_id"],
            "summary": response.content
        })
    
    # Step 3: Generate combined literature review
    summaries_text = ""
    for i, s in enumerate(summaries, 1):
        summaries_text += f"\n--- Paper {i}: {s['title']} ---\n{s['summary']}\n"
    
    lit_chain = lit_review_prompt | llm
    lit_response = lit_chain.invoke({
        "topic": topic,
        "summaries_text": summaries_text
    })
    
    log = f"📖 Reader Agent: Summarized {len(papers)} papers, generated literature review"
    
    return {
        "summaries": summaries,
        "literature_review": lit_response.content,
        "current_agent": "reader",
        "agent_logs": [log]
    }


# === Quick test ===
if __name__ == "__main__":
    from agents.search_agent import search_node
    
    print("📖 Testing Reader Agent...\n")
    
    # First run search agent
    test_state: ResearchState = {
        "topic": "Retrieval Augmented Generation",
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
    
    # Get papers from search agent
    print("Step 1: Running Search Agent...")
    search_result = search_node(test_state)
    test_state.update(search_result)
    print(f"  Found {len(test_state['papers'])} papers\n")
    
    # Run reader agent
    print("Step 2: Running Reader Agent...")
    reader_result = reader_node(test_state)
    
    print(f"\n📋 Summaries generated: {len(reader_result['summaries'])}\n")
    for s in reader_result["summaries"]:
        print(f"--- {s['title'][:60]}... ---")
        print(f"{s['summary'][:200]}...\n")
    
    print("--- LITERATURE REVIEW ---")
    print(reader_result["literature_review"][:500] + "...")
    
    print(f"\n📝 Logs: {reader_result['agent_logs']}")
    print("\n✅ Reader Agent working!")