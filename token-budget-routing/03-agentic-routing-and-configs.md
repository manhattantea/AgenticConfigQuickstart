# 03 — Portable Agentic Routing, Context Hygiene & Config Templates

This blueprint is tool-agnostic and can be dropped into **Antigravity**, **Claude Code**, or **Codex / GPT CLI** with minor path adjustments.

---

## 1. The 3-Lane Routing Rule

Paste this section into your global instructions file (`~/.gemini/config/AGENTS.md`, `~/.claude/CLAUDE.md`, or `~/.codex/AGENTS.md`):

```markdown
### Token-Efficient Model & Subagent Routing
- **Small-query fast path (`≤3` files, single-function edits, direct Q&A):**
  Execute inline on the active default model (`Medium` tier) with zero subagent
  or multi-stage overhead.
- **Exploration quarantine (`>5` files, noisy logs, multi-doc research):**
  Delegate to a read-only `research` / `Explore` subagent (`Model: "inherit"`)
  returning **only** compressed `path:line` citations and a ≤5-line summary so
  raw file reads stay out of the main thread.
- **Approval-gated heavy reasoning (complex architecture, deep multi-file
  debugging, or `/pseudocode` Stage 1):** Ask for 1-line user approval before
  delegating 1–3 planning turns to a `pro` / `High` subagent, then execute
  implementation turns on the default `Medium` parent.
- **Session hygiene:** Suggest `/compact` after completing a major milestone or
  starting a fresh thread after messy multi-turn debugging loops.
```

### Why `Model: "inherit"` for Exploration Subagents?
Under a flat token cap, the savings from a `research` subagent come from **context quarantine** (discarding 50K of raw file reads/logs when the subagent returns 5 lines)—not from downgrading to a weaker model that loops for extra turns.

---

## 2. Context Hygiene Matrix (`/compact` vs. Fresh Thread vs. Fork)

| Action | When to Use | Why It Saves Quota |
| :--- | :--- | :--- |
| **`/compact`** | Mid-project, right after finishing a subtask (e.g., exploration complete, ready to code). | Compresses verbose tool outputs while keeping the active goal; cuts per-turn cache reads immediately. |
| **Fresh Thread** (`/clear` / new session) | After a messy debugging loop with dead ends, failed commands, or stack traces. | Best reset. Paste a 5-line summary of verified facts; stops paying to re-read failed attempts (which also degrade reasoning). |
| **Fork** | Right after loading a clean spec/architecture, to test 2 competing implementations or split independent features. | Reuses the clean cached prefix without cross-polluting branches. **Never fork a messy thread.** |

---

## 3. Two-Stage Architect → Builder Handoff (`/pseudocode` Pattern)

If you use comment-first or plan-first coding (like the 2-stage `/pseudocode` workflow):
1. **Stage 1 (`High` / `pro`, 1–3 turns):** Inspect boundaries, write ~10% real scaffolding + ~90% concrete indented pseudocode directly in the target files, checkpoint locally, and **pause for review**.
2. **Handoff Gate:** Because Stage 2 explicitly re-reads the on-disk files as the sole source of truth (overriding chat history), you can safely **switch down to `Medium`/`Low`**—or run **`/compact`**—before approving Stage 2.
3. **Stage 2 (`Medium`, 10–20 turns):** Implement the reviewed pseudocode in place and run tests. Cuts implementation output burn by **~50%** with zero loss in architectural rigor.

---

## 4. Orchestrator & Hook Configurations

### A. Antigravity (`~/.gemini/antigravity-cli/settings.json`)
Avoid pairing verbose/weak models (e.g., Argon or Hydrogen) in your built-in orchestrator:

```json
{
  "model": "Gemini 4 Neon (Medium)",
  "orchestrator": {
    "planner": "Gemini 4 Neon (High)",
    "executor": "Gemini 4 Neon (Medium)"
  }
}
```

### B. Zero-Token Session Budget Guard Hook (`~/.gemini/config/hooks.json`)
Register [examples/session_budget_guard.py](./examples/session_budget_guard.py) on `PostInvocation`. Because it returns `systemMessage: ""` with `metadata.user_markdown`, **the warning renders inline to you at zero model-token cost**:

```json
{
  "session-budget-guard": {
    "PostInvocation": [
      {
        "type": "command",
        "command": "python3 /path/to/session_budget_guard.py",
        "timeout": 5
      }
    ]
  }
}
```

**Default one-time thresholds (tuned from 72 local transcripts):**
* **Soft `/compact` nudge:** `15` planner steps **OR** `200K` uncached tokens **OR** `1M` cache reads.
* **Fresh-thread warning:** `25` planner steps **OR** `400K` uncached tokens.
* **Model step-down nudge:** `6` planner steps while running on a `High` or `Xhigh` tier.

### C. Adapting to Claude Code
* Put the 3-lane rule in `~/.claude/CLAUDE.md`.
* Map `Medium` → **Sonnet (default)** and `High`/`pro` → **Opus** (via subagent `model: opus` for Stage 1 / architecture design).
* Attach an adapted version of `session_budget_guard.py` to Claude Code's `Stop` hook in `~/.claude/settings.json` reading Claude's JSONL transcript path from stdin.
