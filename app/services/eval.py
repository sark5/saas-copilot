import json
from app.api.rag import ask

def run_eval():
    with open("backend/eval.json") as f:
        data = json.load(f)

    total = len(data)
    ok = 0
    refused = 0

    for item in data:
        question = item.get("question", "")
        if not question:
            continue  # skip invalid entries

        result = ask({"question": question})
        status = result.get("status", "")

        # check expected refusal if defined
        expected_refusal = item.get("expected_refusal", False)
        if status == "ok" and not expected_refusal:
            ok += 1
        elif status == "low_context" and expected_refusal:
            refused += 1
        else:
            # optional: print unexpected cases for debugging
            print(f"Unexpected result: {result}")

    return {
        "total": total,
        "answered": ok,
        "refused": refused
    }
