# 📊 Measured results

[← Back to README](../README.md)

*Live speeds from the reference PC — RTX 3070 8 GB, 32 GB RAM, LM Studio 0.4.30 (Build 1) Stable. These are the tool's own outputs, not estimates.*

## Headline numbers

| Measurement | Tok/s | When |
|---|---|---|
| Fastest TwIL-8B run (LM Studio) | **20.45** | 2026-12-04 15:56 PST |
| `measure_speed` in Bionic (voxtral-realtime-et) | **23.02** | 2026-12-04, Bionic 1.2.4 build 8 |
| Settled speed, TwIL-8B (two back-to-back runs) | ~16 | 2026-12-04 14:17 / 14:23 PST |

---

## The verified runs (TwIL-8B, 2026-12-04)

| Run | Tokens | Total time | Time to 1st token | Tok/s |
|---|---|---|---|---|
| 2026-12-04 13:53 PST | 150 | 8.45 s | 6.48 s | **17.74** |
| 2026-12-04 14:08 PST | 150 | 8.26 s | n/a (v1.2, see below) | **18.15** |
| 2026-12-04 14:17 PST | 150 | 9.34 s | 2.38 s | **16.06** |
| 2026-12-04 14:23 PST | 150 | 9.36 s | 2.23 s | **16.02** |
| 2026-12-04 15:56 PST | 150 | 7.33 s | 2.58 s | **20.45** |

Run history (TwIL-8B): 17.74 → 18.15 → 16.06 → 16.02 → **20.45 tok/s**.

The second run compared itself to the first: **+0.41 tok/s (+2.3%) 🚀 Faster!** The speed then settled around **16 tok/s**: the 14:17 run measured 16.06 (TTFT 2.38 s — the v1.3 fix working, no longer "n/a"), and the 14:23 run measured 16.02 (TTFT 2.23 s), a change of −0.04 tok/s (−0.3%), essentially the same run twice. That stability is what you want from a measurement. Both runs used the same standard prompt, the same 150-token cap, and the same model (`twil-8b`, the TwIL-8B Q4_K_M file at `C:/Users/<you>/.lmstudio/models/webAI-Official/TwIL-8B/TwIL-8B-Q4_K_M-balanced.gguf`).

The 14:08 run is the full report in [Example output](example-output.md). Its time to first token shows "n/a" because v1.2 only watched the answer text and TwIL-8B streams its thinking tokens first — fixed in v1.3.

## The new fastest run — 20.45 tok/s on the max-stable config (2026-12-04 15:56 PST)

TwIL-8B loaded with the max settings from the pre-flight Profile C and did NOT crash — and set the fastest speed yet. The config that produced it:

| Setting | Value |
|---|---|
| GPU offload layers | 40 of 40 (whole model on GPU) |
| Context length | 131,072 |
| K cache type | Q8_0 |
| V cache type | Q8_0 |
| Offload KV Cache to GPU | OFF |
| CPU threads | 8 |
| Flash Attention | ON |
| MTP (speculative decoding) | 3 |
| Keep model loaded | ON |
| mmap | ON |

**Offload KV Cache to GPU OFF is what makes the max 131,072 context safe** — with it OFF the KV cache lives in system RAM and VRAM holds model weights only, so the full 40/40 offload plus max context fits without crashing. (Earlier: KV offload ON at context 120,700 with F16 KV crashed the whole system.)

Full report, standard 300-word prompt ("write me a 300 world long paragraph about AI impact in future!"):

```text
⚡ SPEED TEST — twil-8b
============================================================
  Prompt tokens:       832
  Completion tokens:   150
  Total time:          7.33 s
  Time to 1st token:   2.58 s
  Tokens per second:   20.45 tok/s
------------------------------------------------------------
📊 COMPARED TO PREVIOUS RUN
  Previous:  16.02 tok/s   (9.36 s total, 2.23 s to 1st token)
  Now:       20.45 tok/s   (7.33 s total, 2.58 s to 1st token)
  Change:    +4.43 tok/s   (+27.7%)  🚀 Faster!
============================================================
```

## `measure_speed` verified in Bionic — 23.02 tok/s on voxtral-realtime-et (2026-12-04)

Bionic 1.2.4 build 8, server v1.1.6, Bionic's local API on `localhost:1235` (via the `MODEL_TOOLS_SERVER` env var). First measurement for this model — no previous run yet, so no comparison.

```text
--- RESULT ----------------------------------------------------
⚡ SPEED TEST — voxtral-realtime-et
============================================================
  Prompt tokens:       520
  Completion tokens:   150
  Total time:          6.52 s
  Time to 1st token:   2.18 s
  Tokens per second:   23.02 tok/s
------------------------------------------------------------
📊 COMPARED TO PREVIOUS RUN
  No previous run yet — this is the first measurement.
============================================================
```

This confirms `measure_speed` works in Bionic and correctly uses Bionic's API (`localhost:1235`), not LM Studio's (`localhost:1234`). Both tools are now verified in Bionic 1.2.4 build 8.

## `gguf_preflight` verified in Bionic — full report reproduced (2026-12-04)

The companion tool is confirmed live in Bionic too. After a full quit and relaunch of Bionic 1.2.4 build 8, the model called `gguf_preflight` on the same TwIL-8B file and reproduced the **entire** pre-flight report exactly as printed — header, integrity (GGUF v3, 363 tensors), model details, VRAM math, KV cache table, all three profiles (A Safe 30/8192/Q8_0, B Optimal 40/131072/F16, C Max 40/131072/IQ4_NL), the black-screen warnings, and the footer. Nothing dropped. Same numbers as the LM Studio run (VRAM 8,192 MB, RAM 32,705 MB, Q5_K_S, 40 layers).

### Bionic setup

Bionic's MCP config is `.lmstudio\apps\bionic\.internal\ng-mcp.json`. It uses a `servers` **array** of objects — a different format from LM Studio's `mcp.json` object. The model-tools entry:

```json
{
  "name": "model-tools",
  "description": "Check a GGUF before loading it and measure real tok/s — pre-flight load profiles and speed measurement for the local model.",
  "enabled": true,
  "connection": {
    "type": "stdio",
    "command": "C:\\Python315\\python.exe",
    "args": ["C:/Users/Arin-Mn/.lmstudio/model-tools-mcp.py"],
    "env": {
      "MODEL_TOOLS_SERVER": "http://localhost:1235"
    }
  },
  "id": "<generate a new UUID>"
}
```

Notes:

- **The `id` must be a unique UUID** — generate one (PowerShell: `[guid]::NewGuid()`; Python: `uuid.uuid4()`). Do not copy the id from another install.
- **Use the full Python path as the command** (`C:\Python315\python.exe` on the reference PC) — the same pattern Bionic's other servers use. Bare `python` may not be visible in Bionic's environment.
- **The server path in args uses forward slashes** — `C:/Users/Arin-Mn/.lmstudio/model-tools-mcp.py`.
- **The `env` entry sets the API server to Bionic's `localhost:1235`** — that is what makes `measure_speed` talk to Bionic's API instead of LM Studio's `localhost:1234`. `gguf_preflight` needs no API, so it works in Bionic as-is.
- **Bionic only reads `ng-mcp.json` at startup.** After adding the entry, fully quit Bionic (close the window **and** check Task Manager for a running Bionic process) and relaunch it.
- MCPs and skills are **not shared** between LM Studio and Bionic: each app has its own config (LM Studio: `mcp.json`; Bionic: `ng-mcp.json`), so the server must be added to Bionic separately.

### First try failed, then fixed

The first Bionic test returned **"No MCP server named 'model-tools'"** and the model went into a retry loop — because Bionic had not reloaded `ng-mcp.json` (the file was replaced while Bionic was still running). Fixed by a full quit + relaunch; the retest then worked. If you see that error, stop the looping chat (start a fresh one), fully quit Bionic, relaunch, and check the server is listed and enabled in Bionic's MCP settings before retrying.

Full Bionic setup, step by step: [Install](install.md).

## The broken run — 10.39 tok/s is NOT the model's speed

> [!WARNING]
> Do not quote **10.39 tok/s** as the model's speed. It measures the queue, not the generation.

The run before the verified ones returned **10.39 tok/s** (5,467 completion tokens, 526.30 s total, time to first token **461.22 s**). Here is why:

- The first token took **461.22 seconds** to arrive. Once it did, the remaining 5,466 tokens came in about 65 seconds — roughly 84 tok/s. The model was fast; the request was **queued** behind the looping `measure_speed` calls, which each opened a stream and waited.
- The 10.39 tok/s is the average dragged down by that 461-second wait. It measures the queue, not the generation.
- It also generated 5,467 tokens instead of 150, because the `tok-speed.py` on the PC was an old version without the 150-token cap.

Once the loop stopped and the cap was in place, the first token arrived in 6.48 s and the speed measured 17.74 tok/s. The lesson is in the rules: a slow first token is not a slow model — read time to first token and tokens per second as two different things. Full story: [Fix history](fix-history.md).

## Earlier speeds on this machine (for context)

These are LM Studio's own stats lines from earlier sessions, not tool measurements — included only so the tool's numbers have something to sit next to:

| Model / settings | Tok/s | Notes |
|---|---|---|
| TwIL-8B, first load (ctx 8192, Q8_0 KV, full offload) | 27.84 | LM Studio stats line, 2026-12-03 |
| Qwen3.8-27B IQ2_XXS, offload 30, ctx 8192, Q8_0 KV | 3.66 | LM Studio stats line, 2026-12-03 |
| Qwen3.8-27B IQ2_XXS, full offload 62, ctx 8192, Q4 KV | 12.08 | LM Studio stats line, 2026-12-03 |

Do not compare these directly to the tool's numbers — different models, different settings, different prompts, and LM Studio's stats line is a different measurement than a fresh 150-token API run.

---

## The model

TwIL-8B (webAI-Official), the file the speeds above were measured on:

| | |
|---|---|
| File | `TwIL-8B-Q4_K_M-balanced.gguf` — 4.98 GB |
| Model | Granite8B L2Sv2 S30, architecture `granite` |
| Quantization (as read) | Q5_K_S (the filename says Q4_K_M — most likely a mixed "balanced" quant) |
| Layers / hidden / heads | 40 layers, hidden 4096, 32 attention heads (8 KV heads) |
| FFN / vocab / context | FFN 12800, vocab 100352, native context 131,072 |
| Tensors | 363 |

---

## Hardware the numbers were measured on

| | |
|---|---|
| GPU | Gigabyte AORUS RTX 3070 MASTER 8G — 8,192 MB VRAM (detected via `nvidia-smi`) |
| System RAM | 32 GB — 32,705 MB usable (detected via `GlobalMemoryStatusEx`) |
| CPU | Intel Core i9-9900K, 8 cores / 16 threads — 8 CPU threads used |
| App | LM Studio 0.4.30 (Build 1) Stable |

---

[← Back to README](../README.md)
