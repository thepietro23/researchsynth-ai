"""
RAG Chain — Connects Retrieval with LLM Generation.

This is where the magic happens:
1. User asks a question
2. We retrieve relevant paper chunks from ChromaDB
3. We give those chunks to the LLM as context
4. LLM generates an answer BASED ON the papers (not hallucinating)

This is the core of "Retrieval Augmented Generation".
"""

import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from config import GROQ_API_KEY, GROQ_MODEL
from rag.vector_store import ResearchVectorStore
from rag.chunking import prepare_paper_for_rag
from mcp_server.tools.arxiv_search import search_arxiv


class ResearchRAGChain:
    """
    Complete RAG pipeline:
    Search papers → Store in vector DB → Retrieve relevant chunks → Generate answer
    """
    
    def __init__(self):
        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model_name=GROQ_MODEL,
            temperature=0.3
        )
        self.store = ResearchVectorStore()
        
        # The prompt template that makes RAG work
        self.qa_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are ResearchSynth AI — an expert research assistant.
            
Your job is to answer research questions ONLY using the provided paper excerpts.

Rules:
1. Base your answer ONLY on the provided context
2. Cite papers by their title when referencing them
3. If the context doesn't contain enough info, say so honestly
4. Be specific and technical — this is for researchers
5. Structure your answer clearly

Context from research papers:
{context}
"""),
            ("human", "{question}")
        ])
        
        # Summarization prompt
        self.summary_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are ResearchSynth AI. Summarize the following research papers.

For each paper provide:
1. **Title** and authors
2. **Key Contribution** (1-2 sentences)
3. **Method** used
4. **Key Findings**

Then provide an **Overall Synthesis** connecting all papers.

Papers:
{papers_text}
"""),
            ("human", "Summarize these {count} papers on the topic: {topic}")
        ])
    
    def ingest_papers(self, topic: str, max_papers: int = 5) -> dict:
        """
        Search arXiv and store papers in vector DB.
        
        Args:
            topic: Research topic to search
            max_papers: Number of papers to fetch
        
        Returns:
            Summary of ingested papers
        """
        print(f"🔍 Searching arXiv for: '{topic}'...")
        papers = search_arxiv(topic, max_results=max_papers)
        
        if not papers:
            return {"status": "no_papers_found", "count": 0}
        
        print(f"📥 Storing {len(papers)} papers in knowledge base...")
        total_chunks = 0
        for paper in papers:
            chunks = prepare_paper_for_rag(paper)
            count = self.store.add_paper_chunks(chunks)
            total_chunks += count
            print(f"  ✅ {paper['title'][:60]}... ({count} chunks)")
        
        return {
            "status": "success",
            "papers_found": len(papers),
            "total_chunks": total_chunks,
            "papers": papers
        }
    
    def query(self, question: str, n_results: int = 5) -> dict:
        """
        Ask a question and get an answer based on stored papers.
        
        This is the FULL RAG pipeline:
        1. Retrieve relevant chunks
        2. Format them as context
        3. Send to LLM with the question
        4. Return answer with sources
        """
        # Step 1: Retrieve
        print(f"🔍 Retrieving relevant chunks for: '{question}'...")
        results = self.store.search(question, n_results=n_results)
        
        if not results:
            return {
                "answer": "No papers found in knowledge base. Please ingest papers first.",
                "sources": []
            }
        
        # Step 2: Format context
        context_parts = []
        sources = []
        for i, r in enumerate(results, 1):
            context_parts.append(
                f"[Paper {i}] {r['metadata'].get('title', 'Unknown')}\n{r['text']}"
            )
            source = {
                "title": r["metadata"].get("title", "Unknown"),
                "paper_id": r["metadata"].get("paper_id", ""),
                "relevance": round(1 - r["distance"], 4)  # Convert distance to similarity
            }
            if source not in sources:
                sources.append(source)
        
        context = "\n\n---\n\n".join(context_parts)
        
        # Step 3: Generate answer
        print("🤖 Generating answer...")
        chain = self.qa_prompt | self.llm
        response = chain.invoke({
            "context": context,
            "question": question
        })
        
        return {
            "answer": response.content,
            "sources": sources,
            "chunks_used": len(results)
        }
    
    def summarize_papers(self, topic: str, papers: list[dict]) -> str:
        """
        Generate a literature summary of the papers.
        
        Args:
            topic: Research topic
            papers: List of paper dicts
        
        Returns:
            Structured summary text
        """
        papers_text = ""
        for i, p in enumerate(papers, 1):
            papers_text += f"\n--- Paper {i} ---\n"
            papers_text += f"Title: {p['title']}\n"
            papers_text += f"Authors: {', '.join(p['authors'][:5])}\n"
            papers_text += f"Published: {p['published']}\n"
            papers_text += f"Abstract: {p['abstract']}\n"
        
        chain = self.summary_prompt | self.llm
        response = chain.invoke({
            "papers_text": papers_text,
            "count": len(papers),
            "topic": topic
        })
        
        return response.content
    
    def full_pipeline(self, topic: str, question: str = None, max_papers: int = 5) -> dict:
        """
        Complete pipeline: Search → Store → Summarize → Answer
        
        This is what the frontend will call.
        """
        # Step 1: Ingest papers
        ingest_result = self.ingest_papers(topic, max_papers)
        
        if ingest_result["status"] != "success":
            return {"error": "No papers found for this topic"}
        
        # Step 2: Summarize papers
        print("\n📝 Generating literature summary...")
        summary = self.summarize_papers(topic, ingest_result["papers"])
        
        # Step 3: Answer specific question (if provided)
        answer = None
        if question:
            print(f"\n❓ Answering: '{question}'")
            answer_result = self.query(question)
            answer = answer_result
        
        return {
            "topic": topic,
            "papers": ingest_result["papers"],
            "summary": summary,
            "answer": answer,
            "stats": self.store.get_stats()
        }


# === Full test ===
if __name__ == "__main__":
    print("=" * 60)
    print("  ResearchSynth AI — RAG Chain Test")
    print("=" * 60)
    
    rag = ResearchRAGChain()
    
    # Clear previous data for clean test
    rag.store.clear()
    
    # Run full pipeline
    result = rag.full_pipeline(
        topic="Retrieval Augmented Generation for LLMs",
        question="What are the main challenges in RAG systems?",
        max_papers=3
    )
    
    # Display results
    print("\n" + "=" * 60)
    print("📋 RESULTS")
    print("=" * 60)
    
    print(f"\n📌 Topic: {result['topic']}")
    print(f"📄 Papers found: {len(result['papers'])}")
    
    print("\n--- LITERATURE SUMMARY ---")
    print(result["summary"])
    
    if result["answer"]:
        print("\n--- ANSWER ---")
        print(result["answer"]["answer"])
        print("\n--- SOURCES ---")
        for s in result["answer"]["sources"]:
            print(f"  📎 {s['title'][:60]}... (relevance: {s['relevance']})")
    
    print(f"\n📊 Knowledge Base: {result['stats']}")
    print("\n✅ Full RAG pipeline working!")