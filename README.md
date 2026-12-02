# Token-Budget Routing & Agentic Config Quickstart

Use this repository as a starting point for ideas and pointers into improving your agentic environment.

TL;DR: Check price/performance ratio in your models, gemini hydrogen despite being cheaper than neon on paper it equalizes with it due to 2x output amount.

Configuring dynamic model selection and delegation is best, don't let a high reasoning model explore repositories.


Evidence-backed guide and portable configuration templates for maximizing **reasoning quality per token** in agentic coding CLIs (**Antigravity**, **Claude Code**, **Codex / GPT**, and similar harnesses).

Data snapshot: **December 2026** (Artificial Analysis Intelligence Index v5, official Gemini API pricing, and **72 real local Antigravity conversations**).

---

## Core Findings (TL;DR)

1. **Context length dominates output cost:** Across 72 local agentic conversations, re-read context (`~119M` cache reads) was **~46× larger than output tokens (`~2.6M`)**. Shortening threads via `/compact`, fresh restarts, and subagent quarantine saves more quota than switching to weaker models.
2. **Don't downgrade the model—downgrade the reasoning effort:** Under a flat token cap (e.g., 50M tokens/month), smaller models like **Gemini 4 Hydrogen** burn the same or *more* total tokens per task than **Gemini 4 Neon** because they take ~70% more agent turns (`17.2` vs. `10.1` steps/conv) while scoring 7–14 points lower.
3. **Avoid the `Xhigh` cliff:** Stepping from `High` → `Xhigh` cuts remaining task capacity by **~42%** (`1.7×–1.9×` more output tokens) for only **+1 to +2 Intelligence Index points**.
4. **Separate Architect (1–3 turns) from Builder (10–20 turns):** Run architecture design, hard debugging, or `/pseudocode` Stage 1 on a `High` / `pro` tier, then hand off implementation to `Medium` (or `Low` for mechanical edits). Keep small queries (`≤3` files) strictly inline to avoid subagent system-prompt overhead.

---

## Folder Contents

| File | What's Inside |
| :--- | :--- |
| [01-benchmark-and-quota-economics.md](./01-benchmark-and-quota-economics.md) | Pay-per-dollar vs. flat token-cap tables across Gemini reasoning levels, diminishing-returns math, and an uncontaminated benchmark correlation guide (`MaxxBench`, `LiveBench`, `Terminal-Bench`, `Aider`, `Arena-Hard`). |
| [02-local-usage-telemetry.md](./02-local-usage-telemetry.md) | Real-world proof from 72 local Antigravity sessions correlated directly against public benchmarks, plus a reusable Python audit script. |
| [03-agentic-routing-and-configs.md](./03-agentic-routing-and-configs.md) | Portable 3-lane routing rules, `/compact` vs. fork vs. fresh-thread matrix, `/pseudocode` Stage 1→2 handoff pattern, and adaptation notes for **Antigravity**, **Claude Code**, and **Codex**. |
| [examples/session_budget_guard.py](./examples/session_budget_guard.py) | Zero-token `PostInvocation` hook that tracks live steps/tokens and warns once per tier (`/compact`, fresh thread, and `High`/`Xhigh` step-down). |

---

## Cross-CLI Mapping Quickstart

| Pattern | Antigravity (`agy`) | Claude Code | Codex / GPT CLI |
| :--- | :--- | :--- | :--- |
| **Global Routing Rule** | `~/.gemini/config/AGENTS.md` | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` |
| **Orchestrator / Default Tier** | `settings.json` (`model` = Medium, `orchestrator.planner` = High, `executor` = Medium) | Default Sonnet/Medium; `/model` or subagent `model: opus` for planning | Default medium reasoning effort; escalate to high for specs |
| **Zero-Token Budget Hook** | `PostInvocation` in `hooks.json` (`metadata.user_markdown`) | `Stop` / `PostToolUse` hook in `~/.claude/settings.json` (stderr/system notice) | Wrapper script / post-turn telemetry check |
| **Exploration Quarantine** | `research` subagent (`Model: "inherit"`) returning `path:line` only | Read-only `Explore` / custom subagent returning `path:line` only | Delegated read-only sub-task returning file/line map |
| **Context Reset** | `/compact` or fresh thread | `/compact` or `/clear` | `/compact` or new session |
