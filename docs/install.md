# 📥 Install in LM Studio

[← Back to README](../README.md)

*Full setup for the speed tool: the three files, the `mcp.json` entry, restart rules, and how to use it.*

> **Not LM Studio-only.** This guide covers LM Studio (the host tested live) and Bionic 1.2.4 build 8 (also tested live — see [Bionic setup](#bionic-setup) below). The same stdio entry works in DSH, OpenCode, Claude Desktop, and any MCP host — add it to that host's MCP config. For `measure_speed` on another host, set the API URL through the `MODEL_TOOLS_SERVER` env var in the entry's `env` (server v1.1.6 reads it and passes it to `tok-speed.py`) — do not edit any file. `gguf_preflight` needs no URL change. See the [Works with](../README.md#works-with) table in the README.

## Setup at a glance

| Step | What | Restart? |
|---|---|---|
| 1 | Put the three files in LM Studio's own folder | No |
| 2 | Add the `model-tools` entry to `mcp.json` | Yes — fully quit and relaunch LM Studio |
| 3 | Replace `tok-speed.py` or the history file later | No — read fresh on every call |
| 3 | Replace `model-tools-mcp.py` itself later | Yes — fully quit and relaunch |

---

## 1. Put the three files in LM Studio's own folder

On the reference PC, the final home — chosen so the files are safe from accidental deletion — is directly inside LM Studio's user-data folder:

```text
C:\Users\<you>\.lmstudio\
├── model-tools-mcp.py      ← MCP server v1.1.6
├── tok-speed.py            ← speed measurement v1.3
└── tok-speed-history.json  ← previous runs (pre-seeded with the 17.74 run)
```

All three together. The server looks for the script next to itself first. If the script is missing, the tool does not crash silently — it reports that the script was not found.

The history file is optional: without it, the first run says "No previous run yet — this is the first measurement" and the comparison starts from the second run. The pre-seeded copy already holds the 17.74 tok/s run from 2026-12-04, so the first new run compares to that one straight away. Each run appends itself to the history (newest 20 kept).

> [!NOTE]
> The filenames stay the default names always — `model-tools-mcp.py`, `tok-speed.py`. The version goes **inside** the file only (`SERVER_VERSION`, `VERSION`), never in the filename. A versioned filename breaks `mcp.json`, which points to the exact default path, and the server will not start.

> [!NOTE]
> An optional environment variable, `MODEL_TOOLS_DIR`, can point the server at a different folder for the script. In the normal setup it is not needed, because the script sits next to the server.

---

## 2. Add the server to `mcp.json`

Add only this entry to LM Studio's `mcp.json`:

```json
{
  "mcpServers": {
    "model-tools": {
      "command": "python",
      "args": [
        "C:/Users/<you>/.lmstudio/model-tools-mcp.py"
      ]
    }
  }
}
```

> [!WARNING]
> **Use forward slashes in the path inside JSON.** Writing the Windows path with backslashes breaks on this folder: the `\.` in `.lmstudio` becomes `\.` after a backslash is stripped in a copy, and `\.` is an invalid JSON escape ("bad escaped character"). `C:/Users/<you>/.lmstudio/model-tools-mcp.py` is valid JSON, and Python on Windows accepts forward slashes.

Two other setup lessons from the reference PC:

- **Bare `python` depends on PATH.** If LM Studio cannot find Python even though PowerShell can, use the full interpreter path in `command` instead — the same fix that was needed for the Serena MCP entry on this machine, which uses a full path to `uvx.exe`.
- **Enable only the MCP servers the current task needs.** Every enabled server's tool definitions are injected into every prompt. Enabling a dozen servers costs thousands of context tokens on every message, leaving less room for the conversation. Model Tools is light — two tools — but the rule applies to the whole `mcp.json`.

> [!WARNING]
> **Publish only the `model-tools` entry from `mcp.json`.** A full working `mcp.json` contains other servers and, in at least one case on the reference PC, an authorization token in a header. Never commit a full `mcp.json`, a token, or any other credential.

---

## 3. Restart LM Studio — only when the server file changes

Restart LM Studio so it starts the server. There is nothing else to start, and nothing runs on its own: **MCP tools never call themselves.** The model calls a tool when you ask, or when it decides a request matches the tool. Nothing is measured in the background.

Restart rules, because the files behave differently:

| File changed | Restart LM Studio? |
|---|---|
| `tok-speed.py` | No — the server runs it fresh as a subprocess on every call, so a new script takes effect immediately |
| `tok-speed-history.json` | No — the script reads it fresh on every run |
| `model-tools-mcp.py` (the server itself) | Yes — fully quit LM Studio and relaunch it. The server is a long-running process; a changed server file only loads when LM Studio starts it again. Close the window **and** right-click the tray icon → Quit, then reopen LM Studio. |

---

## How to use it

### In LM Studio chat — measure the loaded model

A working model must be loaded in your host to power the agent — and for `measure_speed`, that loaded model is the one being measured. Ask for the speed:

```text
Use the measure_speed tool to measure the speed of the model currently loaded in LM Studio, and report the result exactly as the tool returns it.
```

The tool runs a fresh 150-token generation through the local API and returns the report: the numbers, the comparison to your previous run of the same model, and the bar graph, as one pre-formatted block the model copies exactly.

> [!NOTE]
> **Report the "Tokens per second" value exactly as shown.** Do not estimate it, calculate it yourself, or round it from the generated text. And never ask the model for its own tok/s — it hallucinates the number.

### On the command line — speed also runs standalone

Measure from PowerShell, no MCP host needed:

```powershell
python "C:\Users\<you>\.lmstudio\tok-speed.py"
```

Useful `tok-speed.py` options:

| Option | Default | What it does |
|---|---|---|
| `prompt` (positional) | The standard 300-word test prompt | Measure a different prompt instead |
| `--server URL` | `http://localhost:1234` | LM Studio API base URL — change it for another host (`http://localhost:1235` for Bionic) |
| `--model ID` | Whatever LM Studio has loaded | Measure a specific model id |
| `--max-tokens N` | `150` | Cap the measured generation (`0` = no cap, direct runs only — the MCP tool always uses the cap) |

Exit codes for `tok-speed.py`: `0` = measured OK, `1` = could not reach LM Studio or no model loaded.

The standard prompt is always the same, so runs compare fairly:

```text
write me a 300 world long paragraph about AI impact in future!
```

("world" is the test prompt's own word — kept as-is so every run measures the same thing.)

---

## Bionic setup

Bionic 1.2.4 build 8 is the latest version tested — **both** tools are confirmed live there. MCPs and skills are **not shared** between LM Studio and Bionic: each app has its own config (LM Studio: `mcp.json`; Bionic: `ng-mcp.json`), so the server must be added to Bionic separately.

| Step | What | Restart? |
|---|---|---|
| 1 | Put the same three files in LM Studio's own folder | No |
| 2 | Add the `model-tools` entry to Bionic's `ng-mcp.json` | Yes — fully quit and relaunch Bionic |
| 3 | Check the server is listed and enabled in Bionic's MCP settings | Before testing |

### 1. Put the same three files in LM Studio's own folder

```text
C:\Users\<you>\.lmstudio\
├── model-tools-mcp.py      ← MCP server v1.1.6
├── tok-speed.py            ← speed measurement v1.3
└── tok-speed-history.json  ← previous runs (pre-seeded with the 17.74 run)
```

The server file is the same one LM Studio uses. Server v1.1.6 reads the API server from the `MODEL_TOOLS_SERVER` environment variable (default `http://localhost:1234` for LM Studio) and passes it to `tok-speed.py` — so set it in the Bionic entry below instead of editing any file.

The history file is optional: without it, the first run says "No previous run yet — this is the first measurement" and the comparison starts from the second run.

### 2. Add the server to Bionic's `ng-mcp.json`

Bionic's MCP config is `.lmstudio\apps\bionic\.internal\ng-mcp.json`. It uses a `servers` **array** of objects — a different format from LM Studio's `mcp.json` object. Add this entry to the array, with the full Python path as the command and the server path in **forward slashes**:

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

### 3. Fully quit and relaunch Bionic

Bionic only reads `ng-mcp.json` at startup: close the window **and** check Task Manager for a running Bionic process, then relaunch it. Check the server is listed and enabled in Bionic's MCP settings before testing.

Restart rules, because the files behave differently:

| File changed | Restart Bionic? |
|---|---|
| `tok-speed.py` | No — the server runs it fresh as a subprocess on every call, so a new script takes effect immediately |
| `tok-speed-history.json` | No — the script reads it fresh on every run |
| `model-tools-mcp.py` (the server itself) | Yes — fully quit Bionic and relaunch it. The server is a long-running process; a changed server file only loads when Bionic starts it again. |

### How to use it in Bionic chat

#### Measure the loaded model

A working model must be loaded in Bionic to power the agent — and for `measure_speed`, that loaded model is the one being measured. Ask for the speed:

```text
Use the measure_speed tool to measure the speed of the model currently loaded in Bionic, and report the result exactly as the tool returns it.
```

The tool runs a fresh 150-token generation through Bionic's local API (`localhost:1235`) and returns the report: the numbers, the comparison to your previous run of the same model, and the bar graph, as one pre-formatted block the model copies exactly.

> [!NOTE]
> **Report the "Tokens per second" value exactly as shown.** Do not estimate it, calculate it yourself, or round it from the generated text. And never ask the model for its own tok/s — it hallucinates the number.

#### Pre-flight a model before loading

Give the model the **full path** to the `.gguf` file and ask for **all three profiles**:

```text
Show me all three load profiles in full — A Safe, B Optimal, and C Max — don't pick just one: C:/Users/<you>/.lmstudio/models/<publisher>/<model>/<file>.gguf
```

**Verified 2026-12-04, Bionic 1.2.4 build 8:**
- `measure_speed` — **23.02 tok/s** on voxtral-realtime-et (150 completion tokens, 6.52 s total, time to 1st token 2.18 s, first run — no previous run yet), via Bionic's API on `localhost:1235`. This confirms the tool uses Bionic's API, not LM Studio's.
- `gguf_preflight` — the model called the tool on the TwIL-8B file and reproduced the **entire** pre-flight report exactly as printed — header, integrity (GGUF v3, 363 tensors), model details, VRAM math, KV cache table, all three profiles, the black-screen warnings, and the footer. Nothing dropped. Same numbers as the LM Studio run (VRAM 8,192 MB, RAM 32,705 MB, Q5_K_S, 40 layers).

> [!WARNING]
> If Bionic says **"No MCP server named 'model-tools'"** and the model loops retrying, Bionic has not reloaded `ng-mcp.json` — the file was replaced while Bionic was still running. Stop the looping chat (start a fresh one), fully quit Bionic, relaunch, and check the server is listed and enabled before retrying. Full detail: [Troubleshooting](troubleshooting.md).

---

## Requirements

- Python 3.8 or newer (the reference PC resolves `python` to Python 3.15, with 3.12 and 3.14 also present)
- LM Studio open, with a model loaded and the local server running (Local Server in the left sidebar — **not** a "Developer tab"); for Bionic, Bionic open with a model loaded and its local server running on `localhost:1235`
- Nothing else — no `pip install`, no dependencies, no accounts

---

[← Back to README](../README.md)
