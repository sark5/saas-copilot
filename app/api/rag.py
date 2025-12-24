from fastapi import APIRouter
from uuid import uuid4

from app.services.retrieval import hybrid_retrieve
from app.services.llm import generate_answer
from app.services.prompt import build_prompt
from app.utils.metrics import METRICS

router = APIRouter(prefix="/rag", tags=["rag"])


SIMILARITY_THRESHOLD = 0.6
MIN_GOOD_CHUNKS = 1


@router.post("/ask")
def ask(payload: dict):
    question = payload.get("question", "").strip()
    trace_id = str(uuid4())

    if not question or len(question) < 5:
        METRICS["total_queries"] += 1
        METRICS["low_context_refusals"] += 1
        return {
            "status": "low_context",
            "answer": "Please ask a clearer question.",
            "sources": [],
            "trace_id": trace_id
        }

    
    chunks = hybrid_retrieve(question, top_k=3)

    good_chunks = [
        c for c in chunks
        if c.get("score", 0) >= SIMILARITY_THRESHOLD
    ]

    if len(good_chunks) < MIN_GOOD_CHUNKS:
        METRICS["total_queries"] += 1
        METRICS["low_context_refusals"] += 1
        return {
            "status": "low_context",
            "answer": "I don't have enough information in the documentation to answer this.",
            "sources": [],
            "trace_id": trace_id
        }

    prompt = build_prompt(good_chunks, question)
    answer = generate_answer(prompt)

    METRICS["total_queries"] += 1
    METRICS["ok"] += 1

    sources = [
        {
            "doc_id": c.get("doc_id"),
            "title": c.get("title"),
            "chunk_text": c.get("chunk_text"),  # ✅ FIXED
            "score": c.get("score"),
        }
        for c in good_chunks
    ]

    return {
        "status": "ok",
        "answer": answer,
        "sources": sources,
        "trace_id": trace_id
    }


@router.get("/metrics")
def metrics():
    return METRICS
