import os
import json
from typing import List

# -------------------------
# Chunking configuration
# -------------------------
CHUNK_SIZE = 400
CHUNK_OVERLAP = 80

# -------------------------
# Paths
# -------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DOCS_PATH = os.path.join(BASE_DIR, "data", "docs")

# -------------------------
# Load documents from JSON files
# -------------------------
def load_docs(path: str = DOCS_PATH) -> List[dict]:
    docs = []

    if not os.path.exists(path):
        return docs

    for file in os.listdir(path):
        if not file.endswith(".json"):
            continue

        file_path = os.path.join(path, file)

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

            # Each file contains a LIST of documents
            if isinstance(data, list):
                docs.extend(data)
            else:
                docs.append(data)

    return docs

# -------------------------
# Split text into chunks
# -------------------------
def chunk_text(text: str) -> List[str]:
    chunks = []
    start = 0

    while start < len(text):
        end = start + CHUNK_SIZE
        chunks.append(text[start:end])
        start = end - CHUNK_OVERLAP

        if start < 0:
            start = 0

    return chunks

# -------------------------
# Prepare chunks for RAG
# -------------------------
def prepare_chunks() -> List[dict]:
    docs = load_docs()
    all_chunks = []

    for doc in docs:
        # Safety checks
        if "body" not in doc or "id" not in doc or "title" not in doc:
            continue

        chunks = chunk_text(doc["body"])

        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "doc_id": doc["id"],
                "title": doc["title"],
                "chunk_id": f"{doc['id']}-{i}",
                "text": chunk
            })

    return all_chunks
