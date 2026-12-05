# ⚡ Token Per Second Model Speed

**LM Studio often won't show you the tokens per second — even with the tok/s option turned on in Settings, the stats line is missing, blank, or never appears, so you have no idea how fast your model actually is. Token Per Second Model Speed asks LM Studio's own local API for the real tokens per second — and shows you the number, the comparison to your last run, and the graph, in one block the model copies exactly.**

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square&logo=python)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/Dependencies-stdlib_only-green?style=flat-square)]()
[![MCP](https://img.shields.io/badge/MCP-2024--11--05-purple?style=flat-square)]()
[![LM Studio](https://img.shields.io/badge/LM_Studio-orange?style=flat-square)]()
[![Bionic](https://img.shields.io/badge/Bionic-blue?style=flat-square)]()
[![DSH](https://img.shields.io/badge/DSH-green?style=flat-square)]()
[![OpenCode](https://img.shields.io/badge/OpenCode-purple?style=flat-square)]()
[![Claude Desktop](https://img.shields.io/badge/Claude_Desktop-red?style=flat-square)]()
[![tok-speed v1.3](https://img.shields.io/badge/tok--speed-v1.3-brightgreen?style=flat-square)]()
[![Server v1.1.6](https://img.shields.io/badge/Server-v1.1.6-blueviolet?style=flat-square)]()
[![License](https://img.shields.io/badge/License-Apache_2.0-blue?style=flat-square)](LICENSE)

---

## Works with

This is **not LM Studio-only** — but be precise about which piece works where. The server speaks standard MCP (2024-11-05) over stdio, so any host that supports stdio MCP servers can run it. The `gguf_preflight` tool is portable to any stdio MCP host — it reads a file and needs no API. The `measure_speed` tool calls the host's local API: LM Studio's is `http://localhost:1234`, Bionic's is `http://localhost:1235`. Server v1.1.6 reads that URL from the `MODEL_TOOLS_SERVER` environment variable (default `http://localhost:1234`), so set it in the host's MCP config instead of editing any file.

| Host | Status |
|---|---|
| **LM Studio** | ✅ Tested — confirmed live in chat |
| **Bionic** | ✅ Tested — `gguf_preflight` confirmed live in Bionic 1.2.4 build 8 (2026-12-04); `measure_speed` ✅ Tested in Bionic 1.2.4 build 8 (2026-12-04) — **23.02 tok/s** on voxtral-realtime-et, first run |
| **DSH** | Should work — standard MCP; set `MODEL_TOOLS_SERVER` to the host's API for `measure_speed` |
| **OpenCode** | Should work — standard MCP; set `MODEL_TOOLS_SERVER` to the host's API for `measure_speed` |
| **Claude Desktop** | Should work — standard MCP; set `MODEL_TOOLS_SERVER` to the host's API for `measure_speed` |
| **Cursor, Cline, Continue, VS Code, Zed, Windsurf** | Should work — standard MCP; set `MODEL_TOOLS_SERVER` to the host's API for `measure_speed` |

`measure_speed` is tested live in LM Studio and in Bionic 1.2.4 build 8 — 23.02 tok/s on voxtral-realtime-et (2026-12-04), via Bionic's API on `localhost:1235`. `gguf_preflight` is tested live in LM Studio and in Bionic 1.2.4 build 8. The others use the same protocol, so the same stdio entry works there too — with the API URL set through `MODEL_TOOLS_SERVER`. Bionic runs inside LM Studio's own Electron process, so it shares the same MCP runtime.

## What it does

**The problem this solves:** LM Studio is supposed to show tokens per second for each reply, but most of the time it doesn't — the stats line is missing, blank, or never appears, even with the tok/s option turned on in Settings. Asking the model for its own speed doesn't help either: it hallucinates a number. So you have a model running and no honest way to know how fast it is. You don't already have this — LM Studio's own number is the one that goes missing, and this tool is the one that measures it for real.

A tiny MCP server for any MCP host with two tools: `measure_speed` and `gguf_preflight`. `measure_speed` sends the standard test prompt to the model loaded in LM Studio through the local API, measures the real generation — prompt tokens, completion tokens, total time, time to first token, tokens per second — and returns a professional speed report: the numbers, a comparison to your previous run of the same model, and a bar graph, as one pre-formatted block.

> **One thing to know:** never ask the model for its own tok/s — it hallucinates the number. The number in the tool output **is** the answer. The tool measures a fresh generation every time; it cannot look back at a past chat message and report that message's speed, because that number only exists in LM Studio's own stats line.

| | What you get |
|---|---|
| ⚡ | **Real tok/s** — measured from the API, not estimated from text |
| 📊 | **Comparison** — this run vs your previous run of the same model |
| 📈 | **Bar graph** — both runs side by side, scaled to the fastest |
| 🕐 | **Time to first token** — how long the model took to start generating |

**Measure it, don't guess it.**

⚠️ **Never download models from LM Studio Community** — those downloads get corrupted with LM Studio and crash the system on load; download the same model from Hugging Face directly from the publisher instead.

---

## How it works

![Token Per Second Model Speed – 5 Steps](https://raw.githubusercontent.com/ArinMn/token-per-second-model-speed/main/docs/images/how-it-works.svg)

1. **You** — ask in your MCP host.
2. **Model** — in your host, calls the tool.
3. **MCP Server** — model-tools-mcp v1.1.6, over stdio JSON-RPC.
4. **Speed script** — `tok-speed.py` v1.3, runs as a subprocess.
5. **Host API** — streams chat completions from the host's local API (LM Studio `localhost:1234`, Bionic `localhost:1235` via `MODEL_TOOLS_SERVER`).

Pure Python standard library. No pip packages, no accounts. Its only network call is to your own machine's host API.

---

## The algorithm

![Token Per Second Model Speed – 7 Steps](https://raw.githubusercontent.com/ArinMn/token-per-second-model-speed/main/docs/images/algorithm.svg)

1. **Send prompt** — the 300-word test prompt.
2. **Start timer** — stream the reply.
3. **First token** — any kind counts (answer or reasoning).
4. **Count tokens** — usage from the API.
5. **Tok per second** — tokens ÷ seconds.
6. **Compare to previous run** — from the history file.
7. **Draw bar graph** — show the whole report exactly.

The measurement runs in a fixed order: **send the prompt**, **start the timer**, **catch the first token** (answer or reasoning — whichever comes first), **count the tokens from the API's own usage**, **divide tokens by seconds**, **compare to the previous run**, **draw the graph**. Full detail: [docs/architecture.md](docs/architecture.md).

---

## Measured results at a glance

Live result for **TwIL-8B** on the reference PC — RTX 3070 8 GB, 32 GB RAM — 2026-12-04, in LM Studio chat. The model showed the whole report exactly, nothing dropped.

| Run | Tokens | Total time | Time to 1st token | Tok/s |
|---|---|---|---|---|
| 2026-12-04 13:53 PST | 150 | 8.45 s | 6.48 s | **17.74** |
| 2026-12-04 14:08 PST | 150 | 8.26 s | — *(see note)* | **18.15** |
| 2026-12-04 14:17 PST | 150 | 9.34 s | 2.38 s | **16.06** |
| 2026-12-04 14:23 PST | 150 | 9.36 s | 2.23 s | **16.02** |
| 2026-12-04 15:56 PST | 150 | 7.33 s | 2.58 s | **20.45** |

The second run compared itself to the first: **+0.41 tok/s (+2.3%) 🚀 Faster!** The speed then settled around **16 tok/s** (16.06 → 16.02, −0.3% — essentially the same run twice). More results, including the broken 526-second run that taught us what not to trust: [docs/measured-results.md](docs/measured-results.md).

The 15:56 run then broke the plateau: on the max-stable config (40 of 40 offload, context 131,072, Q8_0 KV, KV offload OFF, Flash Attention ON, MTP 3) TwIL-8B measured **20.45 tok/s** — +4.43 tok/s (+27.7%) over the previous 16.02 run, the fastest yet. Full config: [docs/measured-results.md](docs/measured-results.md).

> [!NOTE]
> The 14:08 run shows time to first token as "n/a" — v1.2 only watched the answer text, and TwIL-8B streams its thinking tokens first. **v1.3 fixes that**: it counts the first token of any kind, and the 14:17 run confirms it live — 2.38 s to first token. See [Fix history](docs/fix-history.md).

---

## Quick start

**1. Put the three files in LM Studio's own folder.**

```text
C:\Users\<you>\.lmstudio\
├── model-tools-mcp.py      ← MCP server v1.1.6
├── tok-speed.py            ← speed measurement v1.3
└── tok-speed-history.json  ← previous runs (pre-seeded with the 17.74 run)
```

**2. Add the server to `mcp.json`** — only this entry, path in **forward slashes**:

```json
{
  "mcpServers": {
    "model-tools": {
      "command": "python",
      "args": ["C:/Users/<you>/.lmstudio/model-tools-mcp.py"]
    }
  }
}
```

**3. Fully quit and relaunch LM Studio** (close the window **and** right-click the tray icon → Quit).

Using Bionic, DSH, OpenCode, or another host? Add the same stdio entry to that host's MCP config — the server file is the same — and set `MODEL_TOOLS_SERVER` in the entry's `env` to that host's API URL (`http://localhost:1235` for Bionic). See the [Works with](#works-with) table above. Full Bionic setup (ng-mcp.json, restart rules, test): [Bionic setup](#bionic-setup).

Full install, restart rules, and command-line use: [docs/install.md](docs/install.md).

---

## Bionic setup

Bionic 1.2.4 build 8 is the latest version tested — **both** tools are confirmed live there. MCPs and skills are **not shared** between LM Studio and Bionic: each app has its own config (LM Studio: `mcp.json`; Bionic: `ng-mcp.json`), so the server must be added to Bionic separately.

**1. Put the same three files in LM Studio's own folder.**

```text
C:\Users\<you>\.lmstudio\
├── model-tools-mcp.py      ← MCP server v1.1.6
├── tok-speed.py            ← speed measurement v1.3
└── tok-speed-history.json  ← previous runs (pre-seeded with the 17.74 run)
```

The server file is the same one LM Studio uses. Server v1.1.6 reads the API server from the `MODEL_TOOLS_SERVER` environment variable (default `http://localhost:1234` for LM Studio) and passes it to `tok-speed.py` — so set it in the Bionic entry below instead of editing any file.

**2. Add the server to Bionic's `ng-mcp.json`** — in `.lmstudio\apps\bionic\.internal\`.

Bionic's config uses a `servers` **array** (different from LM Studio's `mcp.json` object). Add this entry to the array, with the full Python path as the command and the server path in **forward slashes**:

```json
{
  "name": "model-tools",
  "description": "Check a GGUF before loading it and measure real tok/s — pre-flight load profiles and speed measurement for the local model.",
  "enabled": true,
  "connection": {
    "type": "stdio",
    "command": "C:\\Python315\\python.exe",
    "args": ["C:/Users/<you>/.lmstudio/model-tools-mcp.py"],
    "env": {
      "MODEL_TOOLS_SERVER": "http://localhost:1235"
    }
  },
  "id": "<generate a new UUID>"
}
```

> [!NOTE]
> The `id` must be a unique UUID — generate one (PowerShell: `[guid]::NewGuid()`; Python: `uuid.uuid4()`). The `env` entry sets the API server to Bionic's `localhost:1235` — that is what makes `measure_speed` talk to Bionic's API instead of LM Studio's `localhost:1234`. `gguf_preflight` needs no API, so it works in Bionic as-is. Use the full Python path as the command — the same pattern Bionic's other servers use — because bare `python` may not be visible in Bionic's environment.

**3. Fully quit and relaunch Bionic.** Bionic only reads `ng-mcp.json` at startup: close the window **and** check Task Manager for a running Bionic process, then relaunch it. Check the server is listed and enabled in Bionic's MCP settings before testing.

**4. Test both tools in a Bionic chat:**

```text
Show me all three load profiles in full — A Safe, B Optimal, and C Max — don't pick just one: C:/Users/<you>/.lmstudio/models/<publisher>/<model>/<file>.gguf
```

```text
Use the measure_speed tool to measure the speed of the model currently loaded in Bionic, and report the result exactly as the tool returns it.
```

**Verified 2026-12-04, Bionic 1.2.4 build 8:**
- `gguf_preflight` — the model called the tool on the TwIL-8B file and reproduced the **entire** pre-flight report exactly as printed — header, integrity (GGUF v3, 363 tensors), model details, VRAM math, KV cache table, all three profiles, the black-screen warnings, and the footer. Nothing dropped. Same numbers as the LM Studio run (VRAM 8,192 MB, RAM 32,705 MB, Q5_K_S, 40 layers).
- `measure_speed` — **23.02 tok/s** on voxtral-realtime-et (150 completion tokens, 6.52 s total, time to 1st token 2.18 s, first run — no previous run yet), via Bionic's API on `localhost:1235`. This confirms the tool uses Bionic's API, not LM Studio's.

> [!WARNING]
> If Bionic says **"No MCP server named 'model-tools'"** and the model loops retrying, Bionic has not reloaded `ng-mcp.json` — the file was replaced while Bionic was still running. Stop the looping chat (start a fresh one), fully quit Bionic, relaunch, and check the server is listed and enabled before retrying. Full detail: [Troubleshooting](docs/troubleshooting.md).

---

## How to ask

A working model must be loaded in your host to power the agent — and for `measure_speed`, that loaded model is the one being measured. Just ask for the speed:

```text
Use the measure_speed tool to measure the speed of the model currently loaded in LM Studio, and report the result exactly as the tool returns it.
```

The tool runs a fresh 150-token generation and returns the report. **Report the "Tokens per second" value exactly as shown — do not estimate it, calculate it yourself, or round it from the generated text.** And never ask the model for its own tok/s: it hallucinates the number.

## 📋 Copy-paste this message

Copy this exactly into your chat. It is the message that makes the model call the `measure_speed` tool and report the real number:

```text
Use the measure_speed tool to measure the speed of the model currently loaded in LM Studio, and report the result exactly as the tool returns it.
```

> **Do not** ask the model for its own tok/s — it hallucinates a number. The number in the tool output is the answer. The tool measures a fresh generation every time; it cannot report the speed of a past chat message.

---

---

## Example output

The real report from the live TwIL-8B run, 2026-12-04 14:08 PST — 18.15 tok/s, compared to the previous 17.74 run. The model showed this whole block exactly, nothing dropped.

```text
⚡ SPEED TEST — twil-8b
============================================================
  Prompt tokens:       470
  Completion tokens:   150
  Total time:          8.26 s
  Time to 1st token:   n/a
  Tokens per second:   18.15 tok/s
------------------------------------------------------------
📊 COMPARED TO PREVIOUS RUN
  Previous:  17.74 tok/s   (8.45 s total, 6.48 s to 1st token)
  Now:       18.15 tok/s   (8.26 s total, n/a to 1st token)
  Change:    +0.41 tok/s   (+2.3%)  🚀 Faster!

  Speed graph (tok/s):
  Previous  ████████████████████ 17.74
  Now       ████████████████████ 18.15
============================================================
```

Full report and what each line means: [docs/example-output.md](docs/example-output.md).

---

## Docs

| Page | What's in it |
|---|---|
| [📥 Install](docs/install.md) | Full setup, `mcp.json`, restart rules, command-line use |
| [🏗️ Architecture](docs/architecture.md) | How it works, the algorithm, the history file, the rules that keep the number honest |
| [📋 Example output](docs/example-output.md) | The full 18.15 tok/s report, line by line |
| [📊 Measured results](docs/measured-results.md) | Live speeds on the reference PC, including the broken run |
| [🛠️ Troubleshooting](docs/troubleshooting.md) | Every common failure and its exact fix |
| [🕘 Fix history](docs/fix-history.md) | v1.1 → v1.3 — what broke, what changed, why the report looks the way it does |
| [🚀 Posting](docs/posting.md) | Repo layout and pre-push checklist |

---

*tok-speed v1.3 / MCP server v1.1.6. Built 2026-12-04 for a single RTX 3070 workstation running LM Studio, after one too many guessed numbers. Measure it, don't guess it.*
