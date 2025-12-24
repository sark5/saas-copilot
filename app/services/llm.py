from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
import os

MODEL_ID = os.getenv(
    "HF_MODEL_ID",
    "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
)

tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    device_map="auto",
    torch_dtype=torch.float16,
    low_cpu_mem_usage=True
)

def generate_answer(prompt: str) -> str:
    messages = [
        {
            "role": "system",
            "content": "Answer briefly in one short paragraph. Do not repeat."
        },
        {
            "role": "user",
            "content": prompt
        }
    ]

    inputs = tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        return_tensors="pt"
    ).to(model.device)

    with torch.inference_mode():
        outputs = model.generate(
            inputs,
            max_new_tokens=50,
            temperature=0.1,
            eos_token_id=tokenizer.eos_token_id
        )

    decoded = tokenizer.decode(
        outputs[0][inputs.shape[-1]:],
        skip_special_tokens=True
    )

    return decoded.replace("<|assistant|>", "").strip()
