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
[![Server v1.1.5](https://img.shields.io/badge/Server-v1.1.5-blueviolet?style=flat-square)]()
[![License](https://img.shields.io/badge/License-Apache_2.0-blue?style=flat-square)](LICENSE)

---

## Works with

This is **not LM Studio-only** — but be precise about which piece works where. The server speaks standard MCP (2024-11-05) over stdio, so any host that supports stdio MCP servers can run it. The `gguf_preflight` tool is portable to any stdio MCP host. The `measure_speed` tool is the LM Studio-specific piece: it calls LM Studio's local API at `http://localhost:1234`, so on another host you change that URL to the host's own API (Bionic's is `http://localhost:1235`).

| Host | Status |
|---|---|
| **LM Studio** | ✅ Tested — confirmed live in chat |
| **Bionic** | Should work — same company, same MCP runtime as LM Studio; change the API URL to `localhost:1235` for `measure_speed` |
| **DSH** | Should work — standard MCP; change the API URL for `measure_speed` |
| **OpenCode** | Should work — standard MCP; change the API URL for `measure_speed` |
| **Claude Desktop** | Should work — standard MCP; change the API URL for `measure_speed` |
| **Cursor, Cline, Continue, VS Code, Zed, Windsurf** | Should work — standard MCP; change the API URL for `measure_speed` |

LM Studio is the only host tested live for `measure_speed`. The others use the same protocol, so the same stdio entry works there too — with the API URL changed. Bionic is the most certain of the untested hosts — it runs inside LM Studio's own Electron process, so it shares the same MCP runtime.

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

---

## How it works

```mermaid
flowchart TD
    classDef you fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1,font-size:16px,font-weight:bold
    classDef model fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100,font-size:16px,font-weight:bold
    classDef server fill:#ede7f6,stroke:#6a1b9a,stroke-width:2px,color:#4a148c,font-size:16px,font-weight:bold
    classDef script fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20,font-size:16px,font-weight:bold
    classDef api fill:#fce4ec,stroke:#c62828,stroke-width:2px,color:#880e4f,font-size:16px,font-weight:bold

    U(("👤 You<br/>In Your MCP Host")):::you --> M(("🧠 Model<br/>In Your Host")):::model
    M -->|"Tools Call<br/>Stdio JSON-RPC"| S(("Model Tools MCP<br/>Server v1.1.5")):::server
    S -->|"Subprocess"| P(("Tok Speed Py<br/>v1.3")):::script
    P -->|"Streams Chat<br/>Completions"| A(("LM Studio API<br/>Localhost 1234")):::api
```

Pure Python standard library. No pip packages, no accounts. Its only network call is to your own machine's LM Studio API.

---

## The algorithm

```mermaid
flowchart TD
    classDef start fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1,font-size:16px,font-weight:bold
    classDef check fill:#fff8e1,stroke:#f9a825,stroke-width:2px,color:#f57f17,font-size:16px,font-weight:bold
    classDef ok fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20,font-size:16px,font-weight:bold
    classDef report fill:#ede7f6,stroke:#6a1b9a,stroke-width:2px,color:#4a148c,font-size:16px,font-weight:bold

    A(("📤 Send Prompt<br/>300 Word Test")):::start --> B(("⏱️ Start Timer<br/>Stream Reply")):::check
    B --> C(("🪙 First Token<br/>Any Kind Counts")):::check
    C --> D(("📥 Count Tokens<br/>Usage From API")):::ok
    D --> E(("🧮 Tok Per Second<br/>Tokens ÷ Seconds")):::ok
    E --> F(("📊 Compare To<br/>Previous Run")):::report
    F --> G(("📈 Draw Bar Graph<br/>Show Whole Report")):::report
```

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

The second run compared itself to the first: **+0.41 tok/s (+2.3%) 🚀 Faster!** The speed then settled around **16 tok/s** (16.06 → 16.02, −0.3% — essentially the same run twice). More results, including the broken 526-second run that taught us what not to trust: [docs/measured-results.md](docs/measured-results.md).

> [!NOTE]
> The 14:08 run shows time to first token as "n/a" — v1.2 only watched the answer text, and TwIL-8B streams its thinking tokens first. **v1.3 fixes that**: it counts the first token of any kind, and the 14:17 run confirms it live — 2.38 s to first token. See [Fix history](docs/fix-history.md).

---

## Quick start

**1. Put the three files in LM Studio's own folder.**

```text
C:\Users\<you>\.lmstudio\
├── model-tools-mcp.py      ← MCP server v1.1.5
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

Using Bionic, DSH, OpenCode, or another host? Add the same stdio entry to that host's MCP config — the server file is the same — and change the API URL in `tok-speed.py` to that host's API (`localhost:1235` for Bionic). See the [Works with](#works-with) table above.

Full install, restart rules, and command-line use: [docs/install.md](docs/install.md).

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

*tok-speed v1.3 / MCP server v1.1.5. Built 2026-12-04 for a single RTX 3070 workstation running LM Studio, after one too many guessed numbers. Measure it, don't guess it.*
