"""
Knowledge Base Tool — RAG-powered search over stored research papers.

This tool allows the AI agent to:
1. Store papers in the vector database
2. Query stored papers semantically
3. Get stats about what's stored
"""

import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))

from rag.vector_store import ResearchVectorStore
from rag.chunking import prepare_paper_for_rag

# Singleton instance — shared across all tool calls
_store = None

def get_store() -> ResearchVectorStore:
    """Get or create the vector store instance."""
    global _store
    if _store is None:
        _store = ResearchVectorStore()
    return _store


def store_papers(papers: list[dict]) -> dict:
    """
    Store multiple papers in the knowledge base.
    
    Args:
        papers: List of paper dicts from arXiv search
    
    Returns:
        Summary of what was stored
    """
    store = get_store()
    total = 0
    stored = []
    
    for paper in papers:
        chunks = prepare_paper_for_rag(paper)
        count = store.add_paper_chunks(chunks)
        total += count
        stored.append(paper.get("title", "Unknown"))
    
    return {
        "papers_stored": len(stored),
        "total_chunks": total,
        "titles": stored
    }


def query_knowledge_base(query: str, n_results: int = 5) -> list[dict]:
    """
    Search the knowledge base for relevant information.
    
    This is what the agent calls when it needs to find 
    information from previously stored papers.
    
    Args:
        query: Research question or topic
        n_results: Number of results
    
    Returns:
        List of relevant text chunks with metadata
    """
    store = get_store()
    return store.search(query, n_results)


def get_knowledge_base_stats() -> dict:
    """Get statistics about what's in the knowledge base."""
    store = get_store()
    return store.get_stats()


def clear_knowledge_base() -> dict:
    """Clear all stored papers."""
    store = get_store()
    store.clear()
    return {"status": "cleared"}


# === Quick test ===
if __name__ == "__main__":
    from arxiv_search import search_arxiv
    
    print("🔍 Searching arXiv for real papers...")
    papers = search_arxiv("large language model agents", max_results=3)
    
    print(f"\n📥 Storing {len(papers)} papers in knowledge base...")
    result = store_papers(papers)
    print(f"   Stored: {result}")
    
    print("\n🔍 Querying: 'How do LLM agents make decisions?'")
    results = query_knowledge_base("How do LLM agents make decisions?", n_results=3)
    
    for i, r in enumerate(results, 1):
        print(f"\n--- Result {i} ---")
        print(f"Paper: {r['metadata']['title'][:60]}")
        print(f"Text: {r['text'][:200]}...")
    
    print(f"\n📊 Stats: {get_knowledge_base_stats()}")
    print("\n✅ Knowledge base tool working!")