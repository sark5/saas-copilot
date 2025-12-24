def build_prompt(chunks, question):
    context = "\n".join([c["chunk_text"] for c in chunks])

    return f"""Use ONLY the information below to answer the question.
If the answer is not present, say:
"I don't have enough information to answer this."

Context:
{context}

Question:
{question}

Provide a short, direct answer.
"""
