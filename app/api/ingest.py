from fastapi import APIRouter
from app.services.ingestion import prepare_chunks
from app.services.retrieval import index_chunks

router = APIRouter(prefix="/rag", tags=["rag"])


@router.post("/ingest")
def ingest():
    chunks = prepare_chunks()
    index_chunks(chunks)
    return {
        "status": "ingested",
        "chunks": len(chunks)
    }
