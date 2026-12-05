# 🕘 Fix history

[← Back to README](../README.md)

What broke, what changed, and why the report looks the way it does — v1.1 → v1.3, server v1.1.3 → v1.1.6.

## Summary — every fix at a glance

| Version | Problem | Fix | Live proof |
|---|---|---|---|
| tok-speed v1.1 | Full 300-word generation (~400 tokens) timed out the MCP call | Cap the measured generation at 150 tokens | — (never verified in a live chat at the time) |
| Server v1.1.4 / v1.1.5 | Tool waited 900 s; model looped retrying, wrongly claiming localhost:1234 was unreachable | Fail fast in 60 s with a clear error (restart the Local Server, do not keep retrying) | Direct command proved the server IS reachable and TwIL-8B IS loaded |
| — | First token took 461.22 s; run returned 10.39 tok/s | Root cause found: queueing from the looping tool calls, not a broken API | Once the loop stopped, first token arrived in 6.48 s, speed 17.74 tok/s |
| — | Broken run generated 5,467 tokens instead of 150 | PC's `tok-speed.py` was an old version without the cap; replaced with the capped version | v1.1 = 6,860 bytes |
| tok-speed v1.2 + server v1.1.5 | Report was bare numbers | One pre-formatted block: emojis, aligned columns, comparison, bar graph, history file | 2026-12-04 14:08 PST: 18.15 tok/s, +0.41 (+2.3%) 🚀 Faster!, whole block shown exactly |
| tok-speed v1.3 | 18.15 run showed time to first token "n/a" | Count the first token of any kind | 2026-12-04 14:17 PST: 16.06 tok/s, TTFT 2.38 s |
| Server v1.1.6 | `measure_speed` was LM Studio-only (always `localhost:1234`) | Read the API URL from the `MODEL_TOOLS_SERVER` env var | Verified live in Bionic 1.2.4 build 8: 23.02 tok/s on voxtral-realtime-et. Issue #1 closed. |

---

## Why the report looks the way it does

Five design fixes, all learned from real failures — all five concern the speed report and the timeout around it.

### v1.1 — the 150-token cap

The first `measure_speed` ran the full 300-word generation (~400 tokens). On the slowest model that takes 30–60 seconds, and LM Studio's MCP client timed the tool call out — `MCP error -32001: Request timed out` — before it finished. **v1.1 caps the measured generation at 150 tokens.** 150 tokens is a real, stable tok/s sample and finishes in ~10–20 seconds even on the slowest model. The MCP tool always uses the cap; `--max-tokens 0` removes it for direct runs only.

### v1.1.4 / v1.1.5 — fail fast instead of looping

The tool waited up to 900 seconds (15 minutes) for `tok-speed.py`, while LM Studio's MCP client gives up much sooner and reports -32001. When the API hung, the tool never returned a clean error — it was still waiting when LM Studio killed the call — so the model retried, over and over, and wrongly claimed `localhost:1234` was unreachable. **v1.1.4 / v1.1.5 cut the wait to 60 seconds** (a healthy 150-token run finishes in ~10–20 s) and, on timeout, return a specific error: the API accepted the request but returned no tokens, the server is up and a model is loaded, restart the Local Server instead of retrying, and do **not** keep retrying. The loop stops because the tool finally answers.

### The 461-second first token — queueing, not a broken API

The direct command proved the server **is** reachable and the model **is** loaded (it answered "hi" in chat), but the chat-completions stream opened and sent zero tokens — the script hung in `recv_into` waiting for the first chunk, and had to be Ctrl+C'd. The decisive evidence came when the hung command was left to finish: **time to first token 461.22 seconds**, total time 526.30 s, 5,467 completion tokens, 10.39 tok/s. Once the first token arrived, the remaining 5,466 tokens came in about 65 seconds — roughly 84 tok/s. The model was fast; the request was **queued** behind the looping tool calls, each of which opened a stream and waited. A server restart did not fix it while the loop was still running. Once the loop stopped, the first token arrived in **6.48 s** and the speed measured **17.74 tok/s**. The 10.39 tok/s from the broken run does not reflect generation speed — it measures the queue. See [Measured results](measured-results.md).

### The old script without the cap

The broken 526-second run generated **5,467 tokens instead of 150**, because the `tok-speed.py` on the PC was an old version without the 150-token cap. The fix was to replace it with the capped version and verify by size (v1.1 = 6,860 bytes). A stale file in place is the usual cause when a run ignores the cap.

### v1.2 — the professional report

The tool used to return only the bare numbers. **v1.2 prints one pre-formatted block** — emojis (⚡ 📊 🚀/🐢), aligned columns, a comparison to the previous run of the same model, and a bar graph — and the server (v1.1.5) tells the model to show the **entire** report exactly as printed, character for character. The history is saved to `tok-speed-history.json` next to the script, so each run compares to the last one. The pre-seeded history holds the 17.74 tok/s run, so the first v1.2 run compared to it immediately.

Live result, 2026-12-04 14:08 PST: the model showed the whole report exactly — 18.15 tok/s, Previous 17.74 vs Now 18.15, Change +0.41 (+2.3%) 🚀 Faster!, bar graph — nothing dropped. See [Example output](example-output.md).

Real text color is not possible in LM Studio chat, so there is no colored text to lose: the ⚡📊🚀/🐢 emojis are the color system, and they survive because they sit inside the block the model copies.

### v1.3 — the first token of any kind

The 18.15 run showed **time to first token: n/a**. v1.2 only watched the answer text (`delta.content`) for the first token, and TwIL-8B is a reasoning model — it streams its thinking tokens first, so the first token arrived as reasoning text and the timer never saw it. **v1.3 counts the first token of any kind**: answer text, reasoning text (`reasoning_content` / `reasoning`), or a full message. Verified against a mock server in reasoning-first and plain modes (reasoning-first captured 0.50 s where v1.2 would have shown "n/a"). Live test passed 2026-12-04 14:17 PST: 16.06 tok/s, time to first token 2.38 s — no longer "n/a". Confirmed again 14:23 PST: 16.02 tok/s, 2.23 s to first token. No LM Studio restart is needed for the script swap — the script is read fresh on every call.

### v1.1.6 — the server works in Bionic too

`measure_speed` was LM Studio-only: the server called `tok-speed.py` with no server argument, so it always used the default `http://localhost:1234`. Bionic's API is `http://localhost:1235`, so on Bionic the tool would have measured LM Studio's model — or failed if LM Studio was closed. **Server v1.1.6 reads the API URL from the `MODEL_TOOLS_SERVER` environment variable** (default `http://localhost:1234`, so existing LM Studio setups keep working unchanged) and passes it to `tok-speed.py` as `--server`. The `measure_speed` description and the timeout error are now host-neutral — they no longer say "LM Studio" where the host could be Bionic.

Verified on the VM before shipping: syntax clean, MCP handshake returns version 1.1.6, `tools/list` returns both tools, and `measure_speed` passes the env var through to `tok-speed.py` (tested with a dummy port — the error named that port, proving the plumbing).

`gguf_preflight` is **verified live in Bionic 1.2.4 build 8** (2026-12-04): after a full quit + relaunch of Bionic, the model called the tool on the TwIL-8B file and reproduced the entire pre-flight report exactly as printed — header, integrity, model details, VRAM math, KV table, all three profiles, warnings, footer. Nothing dropped. Same numbers as the LM Studio run. Bionic's config is `ng-mcp.json` (a `servers` array, different from LM Studio's `mcp.json`), and the entry sets `MODEL_TOOLS_SERVER` to `http://localhost:1235`. **First try failed** with "No MCP server named 'model-tools'" and a retry loop, because Bionic had not reloaded `ng-mcp.json` — fixed by a full quit (Task Manager check) + relaunch. `measure_speed` is now **verified live in Bionic 1.2.4 build 8** (2026-12-04): **23.02 tok/s** on voxtral-realtime-et — 150 tokens, 6.52 s total, time to first token 2.18 s, first run for this model, via Bionic's API on `localhost:1235`. Issue #1 is closed.

---

## Fix history

| Date | What happened | Result |
|---|---|---|
| 2026-12-03 | MCP server built — pure stdlib, stdio, two tools (`gguf_preflight` + `measure_speed`). Tested end-to-end over stdio: initialize, `tools/list`, the tools. | Server v1.1.0 working |
| 2026-12-03 evening | The 300-word generation (~400 tokens) exceeded LM Studio's MCP tool-call timeout | **tok-speed v1.1:** caps the measured generation at 150 tokens (~10–20 s even on the slowest model). Never verified in a live chat at the time. |
| 2026-12-04 | `measure_speed` timed out in a live chat (MCP error -32001) and the model looped retrying, wrongly claiming localhost:1234 was unreachable | Direct command proved the server IS reachable and TwIL-8B IS loaded (it answered "hi" in chat) — but the API stream opened and sent zero tokens. **Server v1.1.4 / v1.1.5:** the tool now waits 60 s and returns a clear error (restart the Local Server, do not keep retrying) instead of hanging for 900 s. |
| 2026-12-04 | The hung direct command was left to finish: first token 461.22 s, total 526.30 s, 5,467 tokens, 10.39 tok/s | Root cause found: **queueing from the looping tool calls**, not a broken API. Once the first token arrived the rest came at ~84 tok/s. The 10.39 number measures the queue, not the model. |
| 2026-12-04 | The broken run generated 5,467 tokens instead of 150 | The PC's `tok-speed.py` was an old version without the cap. Replaced with the capped version. |
| 2026-12-04 | Live test passed: **17.74 tok/s** (150 tokens, 8.45 s total, TTFT 6.48 s) | `measure_speed` verified working in a live LM Studio chat for the first time. |
| 2026-12-04 | Report was bare numbers — Arin asked for colors, emojis, columns, and a graph comparing to the previous run | **tok-speed v1.2 + server v1.1.5:** one pre-formatted block with emojis, aligned columns, comparison to the previous run, bar graph, history in `tok-speed-history.json` (pre-seeded with the 17.74 run). Live test passed 2026-12-04 14:08 PST: **18.15 tok/s**, +0.41 (+2.3%) 🚀 Faster!, whole block shown exactly. |
| 2026-12-04 | The 18.15 run showed time to first token "n/a" | TwIL-8B streams thinking tokens first; v1.2 only watched answer text. **tok-speed v1.3:** counts the first token of any kind. Verified against a mock server in reasoning-first and plain modes. Live test passed 2026-12-04 14:17 PST: 16.06 tok/s, TTFT 2.38 s. |
| 2026-12-04 | `measure_speed` was LM Studio-only (always `localhost:1234`); Bionic's API is `localhost:1235` | **Server v1.1.6:** reads the API URL from the `MODEL_TOOLS_SERVER` env var (default `localhost:1234`) and passes `--server` to `tok-speed.py`; description and timeout error are host-neutral. `gguf_preflight` **verified live in Bionic 1.2.4 build 8** — entire report reproduced exactly. First try failed ("No MCP server named 'model-tools'") because Bionic had not reloaded `ng-mcp.json` — fixed by a full quit + relaunch. `measure_speed` **verified live in Bionic 1.2.4 build 8** — 23.02 tok/s on voxtral-realtime-et (150 tokens, 6.52 s, TTFT 2.18 s), via `localhost:1235`. Issue #1 closed. |

---

[← Back to README](../README.md)
