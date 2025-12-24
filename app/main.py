from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

from app.api import auth, rag, ingest
from app.db.session import Base, engine


from app.services.ingestion import prepare_chunks
from app.services.retrieval import index_chunks


app = FastAPI(title="SaaS Support Copilot")


Base.metadata.create_all(bind=engine)


cors_origins = os.getenv("CORS_ORIGINS")
allow_origins = cors_origins.split(",") if cors_origins else ["http://localhost:5173"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth.router)
app.include_router(rag.router)
app.include_router(ingest.router)

# -----------------------------------
# 🔥 LOAD VECTOR STORE AT STARTUP
# -----------------------------------
@app.on_event("startup")
def load_vectors_on_startup():
    chunks = prepare_chunks()

    if not chunks:
        print("⚠️ No documents found. Vector store NOT loaded.")
        return

    index_chunks(chunks)
    print(f"✅ Loaded {len(chunks)} chunks into memory at startup")

# -----------------------------------
# Health check
# -----------------------------------
@app.get("/health")
def health():
    return {"status": "ok"}
@app.get("/")
def root():
    return {
        "message": "SaaS Support Copilot API is running",
        "docs": "/docs"
    }
