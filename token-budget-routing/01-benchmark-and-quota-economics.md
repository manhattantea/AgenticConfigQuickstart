# 01 — Benchmark & Quota Economics (API Dollars vs. Flat Token Cap)

> **Billing mechanic:** Hidden thinking/reasoning tokens are billed at the **standard output token rate**. Base per-token pricing stays flat across `Low` / `Medium` / `High` / `Xhigh`; cost and quota multipliers come entirely from extra internal reasoning tokens.

All composite scores and per-task costs below come from **Artificial Analysis Intelligence Index (v5)** evaluations and Google AI Studio standard rates as of **December 2026** (post-Nov 30, 2026 standard rates for Carbon/Argon; promo rates through Dec 31, 2026 noted for 3.7/3.8 Flash).

---

## 1. Within-Model Reasoning Scaling (Pay-Per-Dollar API)

| Model & Level | API Rate (In / Out per 1M) | Avg Cost / Task | Mult vs. Own `Low` | Step Mult | Marginal $/Pt | Reasoning Capability (AA Index v5) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Gemini 4 Hydrogen — `Low`** | $1.50 / $7.50 | $0.29 | 1.00× | — | — | **27** *(baseline)* |
| **Gemini 4 Hydrogen — `Medium`** | $1.50 / $7.50 | $0.80 | 2.76× | 2.76× | $0.04 / pt | **41** *(+14 pts)* |
| **Gemini 4 Hydrogen — `High`** *(default)* | $1.50 / $7.50 | $1.87 | 6.45× | 2.34× | $0.11 / pt | **51** *(+10 pts; ~58.8% HLE-Diamond)* |
| **Gemini 4 Hydrogen — `Xhigh`** | $1.50 / $7.50 | $3.16 | 10.90× | 1.69× | $0.43 / pt | **54** *(+3 pts; ~96.8% GPQA Diamond)* |
| **Gemini 4 Neon — `Low`** | $3.00 / $15.00 | $0.88 | 1.00× | — | — | **44** *(baseline; ~3.7 min/task)* |
| **Gemini 4 Neon — `Medium`** | $3.00 / $15.00 | $1.90 | 2.16× | 2.16× | $0.09 / pt | **55** *(+11 pts; ~8.3 min/task)* |
| **Gemini 4 Neon — `High`** *(default)* | $3.00 / $15.00 | $3.74 | 4.25× | 1.97× | $0.37 / pt | **60** *(+5 pts; ~14.8 min/task)* |
| **Gemini 4 Neon — `Xhigh`** | $3.00 / $15.00 | $6.44 | 7.32× | 1.72× | $1.35–$2.70 / pt | **61–62** *(+1–2 pts; ~71.3% HLE-Diamond, ~21.5 min/task)* |

### Cross-Model Reference (Other Current Gemini Tiers)
* **Gemini 4 Carbon (`$4/$20`):** `Medium` ~$5.50–$6.59/task (score **~59**); `High` ~$7.76–$8.74/task (score **60**). Matches Neon `High` at >2× the cost due to high token verbosity.
* **Gemini 4 Argon (`$4/$20`):** `Medium` score **~48**; `High` ~$7.06–$9.95/task (score **~50–51**). Outclassed by Neon `Medium`/`High` on both cost and score.
* **Gemini 3.8 Flash (`$0.75/$3.75` promo through Dec 31, 2026; `$1.50/$7.50` Jan 1, 2027):** `High` reaches **59** (~$0.58 single-shot, up to $3.02+ on verbose agent loops).
* **Gemini 3.7 Flash (`$0.75/$3.75` promo):** `Low` **51** → `Medium` **53** → `High` **56** (~340 tok/s speed leader).

---

## 2. Flat Token-Cap Economics (Example: 50M-Token Subscription)

When every model deducts **1:1 flat tokens** from a subscription cap, per-token dollar pricing disappears and **token verbosity becomes the only cost**.

Because all Gemini 4 models share the exact same **5:1 output-to-input price ratio**, dividing `Avg Cost / Task` by the model's output rate yields **output-equivalent tokens per task** with exact relative scaling:

| Model & Level | Est. Tokens / Task (Out-Eq) | Tasks per 50M Cap | Token Mult vs. `Neon Low` | Reasoning Capability (AA Index v5) |
| :--- | :--- | :--- | :--- | :--- |
| **Gemini 4 Hydrogen — `Low`** | ~39K | ~1,290 tasks | 0.66× | **27** *(trivial extraction/formatting only)* |
| **Gemini 4 Neon — `Low`** | ~59K | ~852 tasks | **1.00×** | **44** *(uses 45% fewer tokens than Hydrogen `Med` and beats it)* |
| **Gemini 4 Hydrogen — `Medium`** | ~107K | ~469 tasks | 1.81× | **41** *(dominated by Neon `Low`)* |
| **Gemini 4 Neon — `Medium`** | ~127K | ~395 tasks | **2.16×** | **55** *(**best daily driver**)* |
| **Gemini 4 Hydrogen — `High`** | ~249K | ~201 tasks | 4.25× | **51** *(identical token burn to Neon `High`, -9 pts)* |
| **Gemini 4 Neon — `High`** | ~249K | ~201 tasks | **4.25×** | **60** *(**best frontier tier**)* |
| **Gemini 4 Carbon — `Medium`** | ~303K | ~165 tasks | 5.14× | **~59** *(22% more tokens than Neon `High` for -1 pt)* |
| **Gemini 4 Carbon — `High`** | ~413K | ~121 tasks | 7.00× | **60** *(66% more tokens than Neon `High` for +0 pts)* |
| **Gemini 4 Hydrogen — `Xhigh`** | ~421K | ~119 tasks | 7.14× | **54** *(3.3× more tokens than Neon `Medium` for -1 pt)* |
| **Gemini 4 Argon — `High`** | ~425K | ~118 tasks | 7.20× | **50–51** *(worst token efficiency)* |
| **Gemini 4 Neon — `Xhigh`** | ~429K | ~116 tasks | **7.32×** | **61–62** *(costs 42% of task capacity vs. `High` for +1–2 pts)* |

### Key Takeaways
* **Never downgrade model (`Neon` → `Hydrogen`) to save quota:** Neon is priced at exactly `2.00×` Hydrogen, and Neon `High` costs `2.00×` Hydrogen `High` (`$3.74` vs. `$1.87`), proving **identical token consumption** for a 9-point drop.
* **Instead, downgrade reasoning effort on the stronger model:**
  * `Neon Xhigh` → `High`: lose **1–2 pts**, save **~42%** tokens.
  * `Neon High` → `Medium`: lose **5 pts**, save **~49%** tokens.
  * `Neon Medium` → `Low`: lose **11 pts**, save **~54%** tokens.

---

## 3. Benchmark Skepticism & Correlation Guide

Composite indexes can mislead: **AA-Omniscience** rewards closed-book trivia memorization (favoring parameter count over reasoning), and static suites suffer from contamination and **benchmaxxing**—exposed by **[MaxxBench](https://unlap.ai/maxxbench/)**, which mutated 89 DeepSWE tasks with minor spec changes (~17 lines) and saw "tied" frontier models drop up to 20+ points due to memorized grader-pleasing.

### What to Track Instead (By Workload)

| Workload | High-Signal Benchmarks | Noise / Low Correlation |
| :--- | :--- | :--- |
| **Real-World Coding** | [MaxxBench](https://unlap.ai/maxxbench/) (anti-benchmaxxing), [SWE-bench Pro/Live](https://www.swebench.com/) (skip saturated Verified), [Terminal-Bench](https://www.tbench.ai/) (CLI autonomy), [Aider Polyglot](https://aider.chat/docs/leaderboards/) (diff accuracy + cost/run), [LiveCodeBench](https://livecodebench.github.io/) (fresh algorithms) | `HumanEval`, `MBPP`, `AA-Omniscience` |
| **Software Architecture & System Trade-offs** | [LiveBench](https://livebench.ai/) (contamination-free monthly reasoning/coding), [SimpleBench](https://simple-bench.com/) (anti-heuristic logic filter), SWE-bench | `MMLU`, `AA-Omniscience` |
| **Technical Knowledge & Lesson Generation** | [LMArena / Arena-Hard](https://lmarena.ai/) (pedagogy, clarity, structure with style control) + GPQA (hard factual precision) | Closed-book trivia indexes |
| **Token Burn & Verbosity Tracking** | [Artificial Analysis](https://artificialanalysis.ai/) (Tokens to Run Index, Cost/Task, Pareto frontier), [OpenRouter Rankings](https://openrouter.ai/rankings), [LLM-Stats](https://llm-stats.com/) | Sticker $/1M rates without verbosity context |
