# 04 — Modern CLI Tooling, Code-Indexing MCP & Lifecycle Hooks

Token-efficient agentic workflows rely as much on **fast, compact CLI tools** as on model routing. Legacy tools (`grep`, `find`, `sed`) either dump noisy ignored directories (`node_modules/`, `.git/`) into context or require brittle multi-turn shell escaping.

---

## 1. Preferred Local CLI Toolchain

| Category | Tools | Exact Usage Pattern | Why It Saves Tokens & Turns |
| :--- | :--- | :--- | :--- |
| **Search & Inspect** | `rg`, `fd`, `bat`, `fzf` | `rg -n '(p1\|p2)'`, `fd -e ext '(n1\|n2)'`, `bat --paging=never` | Respects `.gitignore` by default; combines multiple patterns into one call instead of 3–4 sequential searches. |
| **Refactor & Replace** | `ast-grep`, `ruplacer`, `sd` | `ast-grep -p '...' -r '...' -U`, `ruplacer --go --subvert`, `sd -F` | Syntax-aware structural edits (`ast-grep`) and literal string replacement (`sd -F`) eliminate `sed` escaping bugs and multi-file edit loops. |
| **Structured Data** | `jq`, `sponge`, `yq` | `jq '...' f.json \| sponge f.json`, `yq -i '...' f.yaml` | Clean in-place JSON/YAML/TOML/XML mutations without rewriting entire config files through the LLM. |
| **Runtimes & Shims** | `uv`, `uvx`, `mise`, `just` | `uv run`, `uvx <tool>`, `mise` shims, `just <recipe>` | Instant ephemeral tool/MCP execution (`uvx`) and consistent tool resolution inside non-login agent daemon shells (`~/.local/share/mise/shims`). |
| **Format & Lint** | `ruff`, `biome`, `treefmt` | `ruff check --fix && ruff format`, `biome check --write`, `treefmt` | Fast verification pass at the end of a task; format-only hooks run automatically on every edit. |

---

## 2. Code-Indexing MCP (`jcodemunch`)

Instead of reading 800-line files to find one function signature or caller chain, index the repository and query symbol bodies/callers directly via MCP:

```json
{
  "mcpServers": {
    "jcodemunch": {
      "command": "uvx",
      "args": ["jcodemunch-mcp"],
      "disabled": false
    }
  }
}
```

**3-Tier Discovery Rule (for `AGENTS.md` / `CLAUDE.md`):**
1. **Inline (`≤3` known files or unindexed languages):** batch `read_file` + one combined `rg`/`fd` query.
2. **Indexed symbols & callers:** query `jcodemunch` for symbol bodies, call hierarchies, and blast radius instead of full-file reads.
3. **Subagent quarantine (`>5` unknown files, noisy logs, or multi-doc research):** delegate to a read-only `research` subagent (`Model: "inherit"`) returning only `path:line` citations.

---

## 3. Lifecycle Hooks Stack (`hooks.json`)

Three lightweight Python hooks cover safety, formatting, and token-budget awareness:

| Hook Event | Script | What It Does |
| :--- | :--- | :--- |
| **`PreToolUse`** | `scope_guard.py` | Enforces active workspace scope and blocks accidental WSL2 `/mnt/` traversal (which stalls tools on 9P mounts). |
| **`PostToolUse`** | `auto_format.py` | Runs fast, **format-only** `ruff` (`.py`/`.pyi`) and `biome` (`.js`/`.ts`/`.json`) on edited workspace files without deleting unused imports or breaking `/pseudocode` Stage 1 stubs. Prepends `~/.local/share/mise/shims` and `~/.local/bin` to `PATH`. |
| **`PostInvocation`** | `session_budget_guard.py` | Reads live `transcriptPath` and emits zero-token `user_markdown` nudges once per tier (`/compact`, fresh thread, and `High`/`Xhigh` step-down). |

---

## 4. Permission Baseline (`settings.json`)

Auto-allowing read-only and deterministic CLI tools removes approval friction while keeping destructive commands gated:

```json
{
  "permissions": {
    "allow": [
      "command(rg)",
      "command(fd)",
      "command(jq)",
      "command(bat)",
      "command(fzf)",
      "command(uv)",
      "command(uvx)",
      "command(mise)",
      "command(node)",
      "command(python3)",
      "command(pytest)",
      "command(git status)",
      "command(git diff)",
      "command(git log)",
      "command(git branch)",
      "mcp(jcodemunch/*)"
    ],
    "ask": [
      "command(sudo)",
      "command(git push)",
      "command(git reset)",
      "command(git clean)",
      "command(rm -rf)",
      "read_file(/mnt/*)",
      "write_file(/mnt/*)"
    ],
    "deny": [
      "write_file(/etc/)",
      "write_file(/mnt/c/Windows/)"
    ]
  }
}
```
