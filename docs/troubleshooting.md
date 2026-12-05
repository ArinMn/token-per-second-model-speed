# 🛠️ Troubleshooting

[← Back to README](../README.md)

*Every common failure and its exact fix.*

> **Start here if setup is not working.** The short version of the setup: (1) all three files together in LM Studio's own folder, (2) the `model-tools` entry in `mcp.json` with the path in forward slashes, (3) fully quit and relaunch LM Studio — and relaunch again after replacing `model-tools-mcp.py` itself. Most failures are one of those three. The tables below cover each symptom with its exact fix. Full install steps: [Install](install.md).

---

## Timeouts and hangs

| Symptom | Cause | Fix |
|---|---|---|
| `MCP error -32001: Request timed out`, and the model keeps retrying in a loop | The tool waited 900 s while LM Studio gave up sooner, so the call never returned a clean error | Update `model-tools-mcp.py` to v1.1.6, which fails fast in 60 s with a clear error telling the model to restart the Local Server instead of retrying. Then fully quit and relaunch LM Studio — the server file only loads on a fresh start. |
| The tool returns "the API accepted the request but returned no tokens" | The Local Server took the request but the model is not generating through the API | Restart the Local Server (Local Server in the left sidebar → off, then on) and try once more. Do **not** keep retrying the tool in a loop. If it persists after a server restart, check the model answers in chat first — if it does not answer there either, unload and reload the model or restart LM Studio. |
| The model says localhost:1234 is not reachable, or that no model is loaded | The model is misreading the timeout as "server down" | Do not let it mislead you. Check directly: run `python C:/Users/<you>/.lmstudio/tok-speed.py` in PowerShell. If it prints a RESULT, the server is up and a model is loaded — the timeout was the tool waiting on a hung generation, not a dead server. |
| The direct command prints the header and then hangs | The API accepted the request and opened the stream, but no tokens are coming back | The server is up and the model is listed, but generation is stuck or queued. Stop any looping chat first (a looping tool call clogs the server), restart the Local Server, then re-run. On the reference PC this was queueing from the looping calls — the first token took 461 s while queued, then 6.48 s once the loop stopped. |

## Missing files and config errors

| Symptom | Cause | Fix |
|---|---|---|
| Model says the tool is not found, or the call errors "not found" | `tok-speed.py` is missing from the server's folder | Put all three files together (on the reference PC: `C:\Users\<you>\.lmstudio\`). No LM Studio restart is needed for a replaced script — the server reads it fresh on each call. |
| `mcp.json` will not parse — "bad escaped character" | A backslash path left `\.` in the JSON | Rewrite the model-tools path with forward slashes: `C:/Users/<you>/.lmstudio/model-tools-mcp.py` |
| LM Studio cannot start the server, but PowerShell runs Python fine | Bare `python` is not visible in LM Studio's environment | Use the full Python path as the `command` in `mcp.json`, the same pattern as a full-path `uvx.exe` entry. |

## Wrong numbers

| Symptom | Cause | Fix |
|---|---|---|
| The run generates thousands of tokens instead of 150 | The `tok-speed.py` on the PC is an old version without the 150-token cap | Replace it with v1.3. Verify by size: v1.1 = 6,860 bytes, **v1.3 = 11,889 bytes**. No LM Studio restart is needed for the script — the server reads it fresh on each call. |
| `Time to 1st token: n/a` | The timer only watched the answer text, and a reasoning model streams its thinking tokens first | Update `tok-speed.py` to v1.3, which counts the first token of any kind (answer, reasoning, full message). No LM Studio restart is needed for the script. |
| The report shows "No previous run yet" | `tok-speed-history.json` is missing, or this is the first run | That is correct behavior, not an error. The comparison appears from the second run onward. To compare against the 17.74 run immediately, use the pre-seeded history file from this repo. |
| The comparison is against a different model | The history holds runs of several models | The tool compares only to the newest run of the **same model** — that is by design. If the previous run shown is not the model you just measured, the history simply has no earlier run of this model yet. |
| The model reports a tok/s number that is not in the tool output | The model guessed it from the generated text | Never ask the model for its own tok/s, and never accept a number that is not in the RESULT block. The tool's number is the answer; ask the model to report it exactly as shown. |
| The model shows only the tok/s number, not the whole report | An old server version returns only the number | Update `model-tools-mcp.py` to v1.1.6, which tells the model to show the ENTIRE report exactly as written. Then fully quit and relaunch LM Studio. |
| The speed is far lower than LM Studio's stats line showed | Different measurement | The tool runs a fresh 150-token API generation; LM Studio's stats line is the speed of a chat message already generated. Same model, different prompt, different context — compare runs made by the tool, not the tool against the stats line. |

## Bionic

| Symptom | Cause | Fix |
|---|---|---|
| The tool works in LM Studio but not in Bionic | `measure_speed` needs the host's API URL; Bionic's is `localhost:1235`, not `localhost:1234` | Server v1.1.6 reads the URL from the `MODEL_TOOLS_SERVER` env var — set it to `http://localhost:1235` in the `env` of the `model-tools` entry in Bionic's `ng-mcp.json`. No file edit needed. `gguf_preflight` and `measure_speed` are both verified in Bionic 1.2.4 build 8 — `measure_speed` measured 23.02 tok/s on voxtral-realtime-et (2026-12-04). |
| Bionic says "No MCP server named 'model-tools'" and the model loops retrying | Bionic had not reloaded `ng-mcp.json` — the file was replaced while Bionic was still running, or Bionic was not fully quit | Stop the looping chat (start a fresh one). Fully quit Bionic (close the window **and** check Task Manager for a running Bionic process), relaunch, and check the server is listed and enabled in Bionic's MCP settings before retrying. Bionic only reads `ng-mcp.json` at startup. |

## Crashes on load

| Symptom | Cause | Fix |
|---|---|---|
| Model crashes on load, or the whole system crashes (black screen / freeze) right after loading a model | The model was downloaded from **LM Studio Community** — those downloads get corrupted with LM Studio (LM Studio 0.4.30 Build 1 has a bug with lmstudio-community models) and crash the system on load | The speed tool cannot fix a corrupted Community download. Re-download the **same model from Hugging Face directly from the publisher** (bartowski, Unsloth, ISTA-DASLab, HauhauCS, whitight, webAI-Official, etc.). Never use LM Studio Community for downloads. |

---

[← Back to README](../README.md)
