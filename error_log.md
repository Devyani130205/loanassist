# Day 1 Experiment Log — LoanAssist

## Experiment 1: Temperature (`0` vs. `1.2`)
- **What I did:** Asked the same personal loan documents question multiple times — first at `temperature=0`, then at `temperature=1.2`.
- **What happened:**
  - At **`temperature=0`**: Both runs gave the **exact same answer** word-for-word (`173` completion tokens, `finish_reason: "stop"`).
  - At **`temperature=1.2`**: Every run gave a **different answer** in wording, structure, and length (`175` completion tokens on one run, and on another run it became so wordy that it hit the `300` token cap and cut off mid-sentence with `finish_reason: "length"`).
- **What I learned:** Use low temperature (`0` or `0.2`) for LoanAssist so policy answers stay consistent, predictable, and safe. High temperature (`1.2`) makes responses too random and can even cause them to run long and get cut off.

---

## Experiment 2: Setting `max_tokens=20` & Checking `finish_reason`
- **What I did:** Set `max_tokens=20` and checked `finish_reason` and `answer`.
- **What happened:**
  - Output was: `'answer': ''`, `'finish_reason': 'length'`, `'completion_tokens': 20`.
  - Because `max_tokens` was only `20`, the model used up all `20` tokens on internal reasoning before it could write any visible answer, so `'answer'` came back completely empty.
- **What I learned:** Our API must always check `finish_reason`. If `finish_reason == "length"`, the answer was cut off (or even empty) and should not be sent straight to a user without handling it (such as retrying with a higher `max_tokens`).

---

## Experiment 3: EMI Calculation Check (`₹5,00,000` at `11%` for `36` months)
- **What I did:** Compared the exact Python formula `EMI = P * r * (1+r)^n / ((1+r)^n - 1)` with `r = 0.11 / 12` against the model's response.
- **What happened:**
  - **Exact formula result:** `₹16,369.36` (around `₹16,370`).
  - **Model result (at `max_tokens=300`):** `'answer': ''`, `'finish_reason': 'length'`, `'completion_tokens': 300`. The model spent all `300` tokens on internal math/reasoning and ran out of tokens before printing the final EMI answer.
- **What I learned:** Reasoning models can burn hundreds of tokens just thinking through math formulas, and raw LLMs should not be trusted alone for financial calculations. In production, EMI should be calculated in Python code and passed to the LLM only to explain in plain words.

---

## Experiment 4: English vs. Hindi `prompt_tokens`
- **What I did:** Asked the same loan question in English and in Hindi, then compared `prompt_tokens` (and increased `max_tokens` to `400` at `temperature=0` to let the full answer finish).
- **What happened:**
  - **English question:** `prompt_tokens = 129` (and `139` for the English EMI prompt).
  - **Hindi question:** `prompt_tokens = 147` (and `157` when Hindi + EMI ran together).
  - When `max_tokens` was `300` at `temperature=1.2`, the Hindi call hit `'finish_reason': 'length'` with `'answer': ''`. After increasing `max_tokens` to `400` at `temperature=0`, the model completed cleanly (`'finish_reason': 'stop'`, `215` completion tokens).
- **What I learned:** Asking the same question in Hindi uses **more `prompt_tokens`** (`147` vs. `129`) than English because Devanagari text splits into more tokens. More tokens means slightly higher cost and requires enough `max_tokens` headroom so responses don't get cut off.