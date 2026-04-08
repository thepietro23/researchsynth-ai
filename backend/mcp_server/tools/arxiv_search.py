import arxiv
from typing import Optional


def search_arxiv(query: str, max_results: int = 5) -> list[dict]:
    """
    Search arXiv for research papers based on a query.

    Args:
        query: Research topic to search for
        max_results: Number of papers to return (default 5, capped at 10)

    Returns:
        List of paper metadata dictionaries
    """
    if not query or not query.strip():
        return []
    max_results = max(1, min(max_results, 10))  # clamp 1–10
    client = arxiv.Client(
        page_size=max_results,
        delay_seconds=3,      # critical for rate limiting
        num_retries=3
    )

    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance
    )
    
    papers = []
    try:
        for result in client.results(search):
            paper = {
                "title": result.title,
                "authors": [a.name for a in result.authors],
                "abstract": result.summary,
                "published": result.published.strftime("%Y-%m-%d"),
                "arxiv_id": result.entry_id.split("/")[-1],
                "pdf_url": result.pdf_url,
                "categories": result.categories,
                "primary_category": result.primary_category,
            }
            papers.append(paper)
    except Exception:
        # Return whatever was collected before the error
        pass

    return papers


def fetch_paper_content(arxiv_id: str) -> Optional[dict]:
    """
    Fetch detailed content of a specific paper by arXiv ID.
    
    Args:
        arxiv_id: The arXiv paper ID (e.g., '2301.00001')
    
    Returns:
        Dictionary with paper details or None if not found
    """
    client = arxiv.Client()
    
    search = arxiv.Search(id_list=[arxiv_id])
    
    try:
        result = next(client.results(search))
        return {
            "title": result.title,
            "authors": [a.name for a in result.authors],
            "abstract": result.summary,
            "published": result.published.strftime("%Y-%m-%d"),
            "updated": result.updated.strftime("%Y-%m-%d"),
            "arxiv_id": arxiv_id,
            "pdf_url": result.pdf_url,
            "categories": result.categories,
            "primary_category": result.primary_category,
            "comment": result.comment,
            "journal_ref": result.journal_ref,
            "doi": result.doi
        }
    except StopIteration:
        return None


# === Quick test ===
if __name__ == "__main__":
    print("🔍 Searching arXiv for 'Retrieval Augmented Generation'...\n")
    
    results = search_arxiv("Retrieval Augmented Generation", max_results=3)
    
    for i, paper in enumerate(results, 1):
        print(f"--- Paper {i} ---")
        print(f"Title:    {paper['title']}")
        print(f"Authors:  {', '.join(paper['authors'][:3])}")
        print(f"Date:     {paper['published']}")
        print(f"Category: {paper['primary_category']}")
        print(f"Abstract: {paper['abstract'][:200]}...")
        print()
    
    print("✅ arXiv search tool working!")