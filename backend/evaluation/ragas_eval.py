"""
RAGAS-style Evaluation for ResearchSynth AI
============================================
Evaluates three core RAG quality dimensions:

1. Faithfulness     — Does the literature review only claim things supported by retrieved chunks?
2. Context Recall   — Are the key findings actually present in the knowledge base?
3. Answer Relevance — Is the literature review relevant to the original topic?

We use the same Groq LLM (llama-3.1-8b-instant) as a judge so no extra API keys are needed.
Each metric is scored 0.0–1.0. A combined RAGAS score is the arithmetic mean.

Usage:
    python -m evaluation.ragas_eval --topic "transformer attention mechanisms"
"""

import sys, os, json, argparse
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from langchain_groq import ChatGroq
from langchain.prompts import ChatPromptTemplate
from rag.vector_store import ResearchVectorStore
from config import GROQ_API_KEY, GROQ_MODEL


llm = ChatGroq(api_key=GROQ_API_KEY, model=GROQ_MODEL, temperature=0)
store = ResearchVectorStore()


# ──────────────────────────────────────────────
# Metric 1: Faithfulness
# ──────────────────────────────────────────────

FAITHFULNESS_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an impartial evaluator checking factual faithfulness.
Given a literature review and the source paper chunks it was written from,
identify how many claims in the review are directly supported by the chunks.

Respond with ONLY a JSON object:
{{
  "supported_claims": <int>,
  "total_claims": <int>,
  "score": <float 0.0-1.0>,
  "unsupported_examples": [<list of up to 3 unsupported claim snippets>]
}}"""),
    ("human", """LITERATURE REVIEW:
{review}

SOURCE CHUNKS:
{chunks}

Evaluate faithfulness.""")
])

def evaluate_faithfulness(literature_review: str, topic: str) -> dict:
    chunks = store.search(topic, n_results=10)
    chunk_text = "\n---\n".join([c["text"] for c in chunks]) if chunks else "No chunks found."

    chain = FAITHFULNESS_PROMPT | llm
    response = chain.invoke({"review": literature_review[:3000], "chunks": chunk_text[:3000]})

    try:
        result = json.loads(response.content)
    except Exception:
        result = {"score": 0.0, "error": "parse_failed", "raw": response.content[:200]}

    result["metric"] = "faithfulness"
    return result


# ──────────────────────────────────────────────
# Metric 2: Context Recall
# ──────────────────────────────────────────────

RECALL_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are evaluating context recall for a RAG system.
Given a list of key findings and the retrieved context chunks,
determine what fraction of the key findings are traceable back to the chunks.

Respond with ONLY a JSON object:
{{
  "recalled": <int>,
  "total_findings": <int>,
  "score": <float 0.0-1.0>,
  "missed_findings": [<list of findings not found in chunks>]
}}"""),
    ("human", """KEY FINDINGS:
{findings}

RETRIEVED CHUNKS:
{chunks}

Evaluate context recall.""")
])

def evaluate_context_recall(key_findings: list[str], topic: str) -> dict:
    chunks = store.search(topic, n_results=10)
    chunk_text = "\n---\n".join([c["text"] for c in chunks]) if chunks else "No chunks found."
    findings_text = "\n".join(f"- {f}" for f in key_findings)

    chain = RECALL_PROMPT | llm
    response = chain.invoke({"findings": findings_text, "chunks": chunk_text[:3000]})

    try:
        result = json.loads(response.content)
    except Exception:
        result = {"score": 0.0, "error": "parse_failed", "raw": response.content[:200]}

    result["metric"] = "context_recall"
    return result


# ──────────────────────────────────────────────
# Metric 3: Answer Relevance
# ──────────────────────────────────────────────

RELEVANCE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are evaluating answer relevance for a research assistant.
Given a research topic and a literature review, score how relevant and on-topic
the review is on a scale of 0.0 to 1.0.

Respond with ONLY a JSON object:
{{
  "score": <float 0.0-1.0>,
  "on_topic_sentences": <int>,
  "off_topic_sentences": <int>,
  "reasoning": "<one sentence explanation>"
}}"""),
    ("human", """TOPIC: {topic}

LITERATURE REVIEW:
{review}

Evaluate relevance.""")
])

def evaluate_answer_relevance(literature_review: str, topic: str) -> dict:
    chain = RELEVANCE_PROMPT | llm
    response = chain.invoke({"topic": topic, "review": literature_review[:3000]})

    try:
        result = json.loads(response.content)
    except Exception:
        result = {"score": 0.0, "error": "parse_failed", "raw": response.content[:200]}

    result["metric"] = "answer_relevance"
    return result


# ──────────────────────────────────────────────
# Combined RAGAS Score
# ──────────────────────────────────────────────

def run_ragas_evaluation(state: dict) -> dict:
    """
    Run all three RAGAS metrics on a completed research pipeline state.

    Args:
        state: ResearchState dict after pipeline completes

    Returns:
        dict with individual scores + combined ragas_score
    """
    topic = state.get("topic", "")
    literature_review = state.get("literature_review", "")
    key_findings = state.get("key_findings", [])

    print(f"[RAGAS] Evaluating topic: '{topic}'")

    faithfulness = evaluate_faithfulness(literature_review, topic)
    recall = evaluate_context_recall(key_findings, topic)
    relevance = evaluate_answer_relevance(literature_review, topic)

    scores = [
        faithfulness.get("score", 0.0),
        recall.get("score", 0.0),
        relevance.get("score", 0.0),
    ]
    ragas_score = round(sum(scores) / len(scores), 3)

    return {
        "ragas_score": ragas_score,
        "faithfulness": faithfulness,
        "context_recall": recall,
        "answer_relevance": relevance,
        "interpretation": _interpret(ragas_score),
    }


def _interpret(score: float) -> str:
    if score >= 0.85:
        return "Excellent — RAG pipeline is highly faithful and relevant"
    elif score >= 0.70:
        return "Good — minor gaps in faithfulness or recall"
    elif score >= 0.50:
        return "Fair — notable retrieval or faithfulness issues"
    else:
        return "Poor — significant RAG quality problems detected"


# ──────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="RAGAS Evaluation for ResearchSynth AI")
    parser.add_argument("--topic", required=True, help="Research topic")
    parser.add_argument("--review", default="", help="Literature review text (or pipe from file)")
    parser.add_argument("--findings", nargs="+", default=[], help="Key findings list")
    args = parser.parse_args()

    mock_state = {
        "topic": args.topic,
        "literature_review": args.review or f"Placeholder review about {args.topic}",
        "key_findings": args.findings or ["Finding 1", "Finding 2"],
    }

    result = run_ragas_evaluation(mock_state)
    print(json.dumps(result, indent=2))
