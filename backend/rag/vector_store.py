"""
Vector Store Module — Stores and retrieves paper chunks using ChromaDB.

How it works:
1. Paper chunks come in as text
2. We convert them to embeddings (vectors of numbers)
3. Store vectors in ChromaDB
4. When user asks a question, we find the most SIMILAR chunks
5. Return those chunks to the LLM for answer generation

Think of it like a smart search engine for your papers.
"""

import chromadb
from chromadb.utils import embedding_functions
from typing import Optional
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from config import CHROMA_PERSIST_DIR


class ResearchVectorStore:
    """ChromaDB-based vector store for research papers."""
    
    def __init__(self, collection_name: str = "research_papers"):
        """
        Initialize vector store.
        
        Uses sentence-transformers for embeddings (free, runs locally).
        Model: all-MiniLM-L6-v2 — small, fast, good quality.
        """
        # Create ChromaDB client (persistent = data survives restarts)
        os.makedirs(CHROMA_PERSIST_DIR, exist_ok=True)
        self.client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
        
        # Use local model path to avoid re-downloading from HuggingFace
        _base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        _local_model = os.path.join(_base, "data", "models", "all-MiniLM-L6-v2")
        _model_name = _local_model if os.path.isdir(_local_model) else "all-MiniLM-L6-v2"

        # Use sentence-transformers for embeddings (FREE, local)
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=_model_name
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_fn,
            metadata={"description": "ResearchSynth AI paper chunks"}
        )
        
        print(f"[VectorStore] Ready. Collection: '{collection_name}', "
              f"Existing docs: {self.collection.count()}")
    
    def add_paper_chunks(self, chunks: list[dict]) -> int:
        """
        Add paper chunks to the vector store.
        
        Args:
            chunks: List from chunking.py with 'text' and 'metadata'
        
        Returns:
            Number of chunks added
        """
        if not chunks:
            return 0
        
        ids = []
        documents = []
        metadatas = []
        
        for chunk in chunks:
            meta = dict(chunk.get("metadata", {}))
            # ChromaDB requires at least one metadata key
            if not meta:
                meta = {"source": "unknown"}
            paper_id = meta.get("paper_id", "unknown")
            chunk_index = meta.get("chunk_index", 0)
            chunk_id = f"{paper_id}_chunk_{chunk_index}"
            ids.append(chunk_id)
            documents.append(chunk.get("text", "") or "")
            metadatas.append(meta)
        
        # Upsert = add if new, update if exists
        self.collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )
        
        return len(ids)
    
    def search(self, query: str, n_results: int = 5) -> list[dict]:
        """
        Search for relevant chunks using semantic similarity.
        
        This is the RETRIEVAL part of RAG:
        - Your query gets converted to an embedding
        - ChromaDB finds the closest matching chunk embeddings
        - Returns the most relevant paper chunks
        
        Args:
            query: User's question or topic
            n_results: Number of results to return
        
        Returns:
            List of matching chunks with scores
        """
        if self.collection.count() == 0:
            return []
        
        results = self.collection.query(
            query_texts=[query],
            n_results=min(n_results, self.collection.count())
        )
        
        matches = []
        for i in range(len(results["ids"][0])):
            matches.append({
                "id": results["ids"][0][i],
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i]  # Lower = more similar
            })
        
        return matches
    
    def get_paper_ids(self) -> list[str]:
        """Get list of unique paper IDs in the store."""
        if self.collection.count() == 0:
            return []
        
        all_meta = self.collection.get()["metadatas"]
        paper_ids = list(set(m["paper_id"] for m in all_meta))
        return paper_ids
    
    def get_stats(self) -> dict:
        """Get vector store statistics."""
        paper_ids = self.get_paper_ids()
        return {
            "total_chunks": self.collection.count(),
            "unique_papers": len(paper_ids),
            "paper_ids": paper_ids,
        }
    
    def clear(self):
        """Clear all data from the collection."""
        self.client.delete_collection(self.collection.name)
        self.collection = self.client.get_or_create_collection(
            name="research_papers",
            embedding_function=self.embedding_fn
        )
        print("[VectorStore] Cleared.")


# === Quick test ===
if __name__ == "__main__":
    from rag.chunking import prepare_paper_for_rag
    
    # Sample papers (simulating arXiv results)
    papers = [
        {
            "title": "Attention Is All You Need",
            "authors": ["Vaswani", "Shazeer", "Parmar"],
            "published": "2017-06-12",
            "arxiv_id": "1706.03762",
            "abstract": (
                "The dominant sequence transduction models are based on complex "
                "recurrent or convolutional neural networks. We propose a new "
                "architecture, the Transformer, based solely on attention mechanisms, "
                "dispensing with recurrence and convolutions entirely. The Transformer "
                "is more parallelizable and requires less time to train."
            )
        },
        {
            "title": "BERT: Pre-training of Deep Bidirectional Transformers",
            "authors": ["Devlin", "Chang", "Lee"],
            "published": "2018-10-11",
            "arxiv_id": "1810.04805",
            "abstract": (
                "We introduce BERT, a new language representation model. BERT is "
                "designed to pre-train deep bidirectional representations from "
                "unlabeled text by jointly conditioning on both left and right context. "
                "BERT can be fine-tuned with just one additional output layer for "
                "a wide range of tasks such as question answering."
            )
        },
        {
            "title": "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks",
            "authors": ["Lewis", "Perez", "Piktus"],
            "published": "2020-05-22",
            "arxiv_id": "2005.11401",
            "abstract": (
                "Large pre-trained language models store factual knowledge in parameters "
                "but struggle to access and manipulate knowledge. We explore RAG models "
                "that combine pre-trained parametric and non-parametric memory for "
                "language generation. RAG models generate more specific, diverse and "
                "factual language than state-of-the-art parametric models."
            )
        }
    ]
    
    # Initialize vector store
    store = ResearchVectorStore(collection_name="test_collection")
    store.clear()  # Fresh start for test
    
    # Add papers
    print("\n📥 Adding papers to vector store...\n")
    for paper in papers:
        chunks = prepare_paper_for_rag(paper)
        count = store.add_paper_chunks(chunks)
        print(f"  ✅ Added '{paper['title'][:50]}...' → {count} chunks")
    
    # Search
    print("\n🔍 Searching: 'How does attention mechanism work?'\n")
    results = store.search("How does attention mechanism work?", n_results=3)
    
    for i, r in enumerate(results, 1):
        print(f"--- Result {i} (distance: {r['distance']:.4f}) ---")
        print(f"Paper: {r['metadata']['title'][:60]}")
        print(f"Text: {r['text'][:200]}...")
        print()
    
    # Stats
    print(f"📊 Store stats: {store.get_stats()}")
    print("\n✅ Vector store working!")