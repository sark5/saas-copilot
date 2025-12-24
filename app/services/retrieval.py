from sentence_transformers import SentenceTransformer, util
from rank_bm25 import BM25Okapi
import re

# -------------------------
# Globals (in-memory cache)
# -------------------------
VECTOR_STORE = []
EMBEDDINGS = None
bm25 = None
bm25_chunks = None

# Model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Guardrails
SIM_THRESHOLD = 0.6
MIN_CHUNKS = 1


# -------------------------
# Indexing
# -------------------------
def tokenize(text):
    return re.findall(r"\w+", text.lower())


def index_chunks(chunks):
    """
    Called during /rag/ingest
    """
    global VECTOR_STORE, EMBEDDINGS, bm25, bm25_chunks

    VECTOR_STORE = chunks

    if not chunks:
        EMBEDDINGS = None
        bm25 = None
        return

    texts = [c["text"] for c in chunks]

    # Embeddings
    EMBEDDINGS = model.encode(texts, convert_to_tensor=True)

    # BM25
    bm25_chunks = chunks
    tokenized = [tokenize(t) for t in texts]
    bm25 = BM25Okapi(tokenized)


# -------------------------
# Retrieval
# -------------------------
def retrieve(query: str, top_k: int = 5):
    if EMBEDDINGS is None or not VECTOR_STORE:
        return []

    query_emb = model.encode(query, convert_to_tensor=True)
    scores = util.cos_sim(query_emb, EMBEDDINGS)[0]

    top_k = min(top_k, len(VECTOR_STORE))
    values, indices = scores.topk(k=top_k)

    results = []
    for score, idx in zip(values, indices):
        chunk = VECTOR_STORE[int(idx)]
        results.append({
            "chunk_id": chunk["chunk_id"],
            "doc_id": chunk["doc_id"],
            "title": chunk["title"],
            "chunk_text": chunk["text"],
            "score": float(score)
        })

    return results


def hybrid_retrieve(query: str, top_k: int = 5):
    emb_results = retrieve(query, top_k)

    if not bm25:
        return emb_results

    tokenized_query = tokenize(query)
    bm25_scores = bm25.get_scores(tokenized_query)

    bm25_ranked = sorted(
        zip(bm25_chunks, bm25_scores),
        key=lambda x: x[1],
        reverse=True
    )[:top_k]

    combined = {c["chunk_id"]: c for c in emb_results}

    for chunk, score in bm25_ranked:
        cid = chunk["chunk_id"]
        if cid not in combined:
            combined[cid] = {
                "chunk_id": cid,
                "doc_id": chunk["doc_id"],
                "title": chunk["title"],
                "chunk_text": chunk["text"],
                "score": float(score / (score + 10))
            }

    return list(combined.values())[:top_k]
