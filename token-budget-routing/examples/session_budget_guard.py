#!/usr/bin/env python3
"""Antigravity PostInvocation hook: zero-token user_markdown budget & model-tier nudges.

Reads transcriptPath from stdin JSON, computes cumulative planner steps, uncached
(input + output) tokens, cache read tokens, and high-tier steps, and emits each
warning at most once per conversation via metadata.user_markdown (0 model tokens).
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

STATE_PATH = Path("/tmp/agy_budget_guard_state.json")
MAX_TRACKED_CONVS = 200

# Thresholds tuned from 72 real agentic conversations (adjust to your quota)
SOFT_STEPS = 15
SOFT_UNCACHED = 200_000
SOFT_CACHE_READ = 1_000_000

HARD_STEPS = 25
HARD_UNCACHED = 400_000

HIGH_TIER_STEPS = 6


def _is_high_tier(model_name: str) -> bool:
    low = (model_name or "").lower()
    return any(tok in low for tok in ("-high", "-xhigh", "(high)", "(xhigh)", " high", " xhigh"))


def _load_state() -> dict[str, list[str]]:
    try:
        if STATE_PATH.exists():
            data = json.loads(STATE_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
    except Exception:
        pass
    return {}


def _save_state(state: dict[str, list[str]]) -> None:
    try:
        if len(state) > MAX_TRACKED_CONVS:
            keys = list(state.keys())[-MAX_TRACKED_CONVS:]
            state = {k: state[k] for k in keys}
        tmp = STATE_PATH.with_suffix(".tmp")
        tmp.write_text(json.dumps(state), encoding="utf-8")
        os.replace(tmp, STATE_PATH)
    except Exception:
        pass


def _parse_transcript(transcript_path: str) -> tuple[int, int, int, int, str]:
    steps = 0
    uncached = 0
    cache_read = 0
    high_steps = 0
    last_model = ""

    if not transcript_path or not os.path.exists(transcript_path):
        return steps, uncached, cache_read, high_steps, last_model

    with open(transcript_path, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if '"PLANNER_RESPONSE"' not in line:
                continue
            try:
                rec = json.loads(line)
            except Exception:
                continue
            if rec.get("type") != "PLANNER_RESPONSE":
                continue
            steps += 1
            uncached += int(rec.get("input_tokens") or 0) + int(rec.get("output_tokens") or 0)
            cache_read += int(rec.get("cache_read_tokens") or 0)
            model = str(rec.get("model") or "")
            if model:
                last_model = model
            if _is_high_tier(model):
                high_steps += 1

    return steps, uncached, cache_read, high_steps, last_model


def _fmt_k(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    return f"{n / 1_000:.0f}K"


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        print("{}")
        return

    conv_id = str(payload.get("conversationId") or "")
    transcript_path = str(payload.get("transcriptPath") or "")
    model_name = str(payload.get("modelName") or "")

    if not conv_id or not transcript_path:
        print("{}")
        return

    try:
        steps, uncached, cache_read, high_steps, last_model = _parse_transcript(transcript_path)
    except Exception:
        print("{}")
        return

    active_model = last_model or model_name
    state = _load_state()
    fired = set(state.get(conv_id, []))
    notices: list[str] = []

    if "fresh_thread" not in fired and (steps >= HARD_STEPS or uncached >= HARD_UNCACHED):
        fired.add("fresh_thread")
        fired.add("soft_compact")
        notices.append(
            f"**Session budget warning ({steps} steps | {_fmt_k(uncached)} uncached | {_fmt_k(cache_read)} cache read):** "
            "Context is heavy. Consider starting a **fresh thread** with a 5-line summary (or running `/compact`) to avoid re-reading stale turns."
        )
    elif "soft_compact" not in fired and (
        steps >= SOFT_STEPS or uncached >= SOFT_UNCACHED or cache_read >= SOFT_CACHE_READ
    ):
        fired.add("soft_compact")
        notices.append(
            f"**Session budget nudge ({steps} steps | {_fmt_k(uncached)} uncached | {_fmt_k(cache_read)} cache read):** "
            "Run `/compact` at the next milestone to keep per-turn token burn low."
        )

    if "high_stepdown" not in fired and _is_high_tier(active_model) and high_steps >= HIGH_TIER_STEPS:
        fired.add("high_stepdown")
        notices.append(
            f"**Model tier nudge ({high_steps} steps on `{active_model}`):** "
            "If planning or hard debugging is done, consider stepping down to **Medium** for implementation turns."
        )

    if not notices:
        print("{}")
        return

    state[conv_id] = sorted(fired)
    _save_state(state)

    out = {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": "",
                    "metadata": {
                        "user_markdown": "\n\n".join(notices),
                    },
                }
            }
        ]
    }
    print(json.dumps(out))


if __name__ == "__main__":
    main()
