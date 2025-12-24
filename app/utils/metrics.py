# app/utils/metrics.py
METRICS = {
    "total_queries": 0,
    "ok": 0,
    "low_context_refusals": 0,  # <-- add this key
    "bm25_calls": 0,
    "embedding_calls": 0
}
