import os
import time
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.environ["GROQ_API_KEY"])
MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")

SYSTEM_PROMPT = (
    "You are LoanAssist, an assistant for a retail bank's personal loans. "
    "Answer in at most 4 sentences. If you are not sure, say so. "
    "Never promise approval: final decisions are made by a loan officer."
    "पर्सनल लोन के लिए मुझे कौन-से दस्तावेज़ चाहिए?"
)


def ask(question: str, temperature: float = 0, max_tokens: int = 300) -> dict:
    start = time.perf_counter()
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    choice = resp.choices[0]
    return {
        "answer": choice.message.content,
        "finish_reason": choice.finish_reason,
        "prompt_tokens": resp.usage.prompt_tokens,
        "completion_tokens": resp.usage.completion_tokens,
        "latency_s": round(time.perf_counter() - start, 2),
    }


if __name__ == "__main__":
    print(ask("What documents do I need for a personal loan?"))
    
def call_cost_usd(prompt_tokens, completion_tokens, in_per_million, out_per_million):
  return prompt_tokens / 1e6 * in_per_million + completion_tokens / 1e6 * out_per_million
# Illustrative prices only: look up your model's current prices
per_call = call_cost_usd(71, 64, in_per_million=0.05, out_per_million=0.08)
print(f"per call: ${per_call:.7f} per 1M calls: ${per_call * 1e6:,.2f}")


P = 500000
r = 0.11 / 12
n = 36
exact_emi = (P * r * (1 + r) ** n) / ((1 + r) ** n - 1)
print(f"Exact formula EMI: ₹{exact_emi:,.2f}")

res = ask(
    "What is the EMI on ₹5,00,000 at 11% for 36 months?",
    temperature=0.2,
    max_tokens=300,
)
print("Model response:", res)