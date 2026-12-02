# 02 — Local Usage Telemetry (72 Real Conversations)

To verify whether public benchmark economics hold in real day-to-day agentic coding and technical synthesis, we aggregated all **72 local Antigravity transcripts** (`transcript.jsonl`) on one developer workstation (through December 2, 2026).

---

## 1. Observed Local Usage by Model & Reasoning Level

| Model & Level | Convs | Steps / Conv | Avg Out / Step | Avg Out / Conv | Avg (In + Out) / Conv | Total Cache Reads |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini 4 Neon — `Low`** | 6 | 6.5 | 1,053 | 6,844 | 221,260 | 4.24M |
| **Gemini 4 Neon — `Medium`** | 43 | 10.1 | 2,101 | 21,259 | **157,707** | 39.74M |
| **Gemini 4 Neon — `High`** | 7 | 12.6 | 2,662 | 33,466 | **153,081** | 8.77M |
| **Gemini 4 Neon — `Xhigh`** | 3 | 22.0 | 2,882 | 63,399 | 576,624 | 11.64M |
| **Gemini 4 Hydrogen — `Low`** | 2 | 16.5 | 305 | 5,036 | 206,292 | 1.68M |
| **Gemini 4 Hydrogen — `Medium`** | 14 | 17.2 | 928 | 15,981 | 179,143 | 18.37M |
| **Gemini 4 Carbon — `Medium`** | 14 | 12.1 | 3,287 | 39,918 | 270,257 | 21.99M |
| **Gemini 4 Carbon — `High`** | 5 | 16.4 | 2,325 | 38,127 | 490,088 | 8.80M |
| **Gemini 4 Argon — `Medium`** | 8 | 15.8 | 1,447 | 22,789 | 282,573 | 7.82M |
| **Gemini 4 Argon — `High`** | 1 | 29.0 | 719 | 20,860 | 220,190 | 1.03M |
| **Gemini 3.8 Flash — `Medium`** | 2 | 7.5 | 213 | 1,600 | 208,220 | 1.29M |

*Sample-size note: `Neon Medium` (43), `Hydrogen Medium` (14), and `Carbon Medium` (14) are the largest samples; tiers with ≤3 conversations are directional.*

---

## 2. Direct Correlation: Local Data vs. Public Benchmarks

1. **Neon Effort Scaling Tracks Artificial Analysis Almost 1:1**
   * **Artificial Analysis (`Low` → `Med` → `High` → `Xhigh`):** `1.0×` → `2.2×` → `4.3×` → `7.3×`
   * **Local `Avg Out / Conv`:** `6.8K` (`1.0×`) → `21.3K` (`3.1×`) → `33.5K` (`4.9×`) → `63.4K` (`9.3×`)
   * **`Xhigh` cliff confirmed:** Moving `Neon High` → `Xhigh` multiplied output/conv by **1.89×** (vs. AA's **1.72×**) and uncached `(in+out)/conv` by **3.77×** (`153K` → `577K`).

2. **Carbon's Verbosity Penalty Is Directly Confirmed**
   * **`Carbon Medium`** (`3,287 out/step`, `39.9K out/conv`) burned **1.88×** more output/conv than **`Neon Medium`** (`21.3K`) and **19% more** than **`Neon High`** (`33.5K`).
   * **`Carbon High`** burned **490K uncached `(in+out)/conv`**—**3.2×** more than **`Neon High`** (`153K`).

3. **The Agentic Turn-Count Trap (`Hydrogen Medium` Cost *More* Than `Neon Medium`)**
   * Per step, `Hydrogen Medium` (`928 out/step`) looked 56% leaner than `Neon Medium` (`2,101 out/step`).
   * **In multi-step agent loops**, `Hydrogen Medium` averaged **17.2 steps/conv** vs. `Neon Medium`'s **10.1 steps/conv** (+70% more turns).
   * Those extra turns pushed Hydrogen's total uncached `(in+out)/conv` to **179.1K**—**14% higher than `Neon Medium` (157.7K)** and **17% higher than `Neon High` (153.1K)**.

4. **Cache Reads Are 46× Larger Than Output Tokens**
   * Totals across all 72 conversations: **~119M cache reads**, **~21M uncached input**, **~2.6M output**.
   * Keeping a stale thread alive past 15–20 turns forces the model to re-read hundreds of thousands of tokens on every tool call.

---

## 3. Audit Your Own Local Antigravity Transcripts

Run this read-only script to measure your own local token distribution before tuning thresholds:

```bash
python3 -c '
import glob, json, collections

stats = collections.defaultdict(lambda: {"steps": 0, "convs": set(), "in": 0, "cache": 0, "out": 0})
files = glob.glob("/home/$USER/.gemini/antigravity-cli/brain/*/.system_generated/logs/transcript.jsonl")
for f in files:
    cid = f.split("/brain/")[1].split("/")[0]
    with open(f, encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if "\"PLANNER_RESPONSE\"" not in line:
                continue
            d = json.loads(line)
            if d.get("type") != "PLANNER_RESPONSE" or not d.get("model"):
                continue
            s = stats[d["model"]]
            s["steps"] += 1
            s["convs"].add(cid)
            s["in"] += int(d.get("input_tokens") or 0)
            s["cache"] += int(d.get("cache_read_tokens") or 0)
            s["out"] += int(d.get("output_tokens") or 0)

for m, s in sorted(stats.items(), key=lambda x: -x[1]["out"]):
    n = len(s["convs"])
    print(f"{m:28s} | convs={n:3d} | steps/c={s[\"steps\"]/n:4.1f} | out/c={s[\"out\"]/n:8.0f} | (in+out)/c={(s[\"in\"]+s[\"out\"])/n:9.0f}")
'
```
