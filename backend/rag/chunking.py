"""
Chunking Module — Splits paper text into smaller retrievable pieces.

Why chunking?
- LLMs have token limits, can't read full paper at once
- Smaller chunks = more precise retrieval
- Each chunk becomes a searchable unit in vector DB
"""

from langchain_text_splitters import RecursiveCharacterTextSplitter
from typing import Optional


def chunk_paper(
    text: str,
    paper_id: str,
    title: str = "",
    chunk_size: int = 500,
    chunk_overlap: int = 100
) -> list[dict]:
    """
    Split paper text into chunks with metadata.
    
    Args:
        text: Full paper text (abstract + content)
        paper_id: Unique identifier (arXiv ID)
        title: Paper title for metadata
        chunk_size: Characters per chunk (500 is sweet spot)
        chunk_overlap: Overlap between chunks (prevents cutting sentences)
    
    Returns:
        List of chunk dictionaries with text + metadata
    """
    if not text or not text.strip():
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )

    raw_chunks = splitter.split_text(text)
    
    chunks = []
    for i, chunk_text in enumerate(raw_chunks):
        chunks.append({
            "text": chunk_text,
            "metadata": {
                "paper_id": paper_id,
                "title": title,
                "chunk_index": i,
                "total_chunks": len(raw_chunks)
            }
        })
    
    return chunks


def prepare_paper_for_rag(paper: dict) -> list[dict]:
    """
    Takes a paper dict from arXiv search and prepares chunks for RAG.
    Uses abstract as the main content (since we're not downloading full PDFs yet).
    
    Args:
        paper: Paper dictionary from arxiv_search.py
    
    Returns:
        List of chunks ready for vector store
    """
    # Build full text from available fields
    text_parts = []

    title = paper.get("title", "").strip()
    authors = paper.get("authors", [])
    published = paper.get("published", "")
    abstract = paper.get("abstract", "").strip()

    if title:
        text_parts.append(f"Title: {title}")
    if authors:
        text_parts.append(f"Authors: {', '.join(str(a) for a in authors)}")
    if published:
        text_parts.append(f"Published: {published}")
    if abstract:
        text_parts.append(f"Abstract: {abstract}")
    
    full_text = "\n\n".join(text_parts)
    
    chunks = chunk_paper(
        text=full_text,
        paper_id=paper.get("arxiv_id", "unknown"),
        title=paper.get("title", ""),
        chunk_size=500,
        chunk_overlap=100
    )
    
    return chunks


# === Quick test ===
if __name__ == "__main__":
    sample_paper = {
        "title": "Attention Is All You Need",
        "authors": ["Ashish Vaswani", "Noam Shazeer", "Niki Parmar"],
        "published": "2017-06-12",
        "arxiv_id": "1706.03762",
        "abstract": (
            "The dominant sequence transduction models are based on complex "
            "recurrent or convolutional neural networks that include an encoder "
            "and a decoder. The best performing models also connect the encoder "
            "and decoder through an attention mechanism. We propose a new simple "
            "network architecture, the Transformer, based solely on attention "
            "mechanisms, dispensing with recurrence and convolutions entirely. "
            "Experiments on two machine translation tasks show these models to "
            "be superior in quality while being more parallelizable and requiring "
            "significantly less time to train."
        )
    }
    
    chunks = prepare_paper_for_rag(sample_paper)
    
    print(f"📄 Paper: {sample_paper['title']}")
    print(f"📦 Total chunks created: {len(chunks)}\n")
    
    for c in chunks:
        print(f"--- Chunk {c['metadata']['chunk_index']} ---")
        print(f"Text: {c['text'][:150]}...")
        print(f"Metadata: {c['metadata']}")
        print()
    
    print("✅ Chunking module working!")