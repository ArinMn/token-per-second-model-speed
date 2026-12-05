#!/usr/bin/env python3
"""
model-tools-mcp.py — MCP server that exposes the two model tools to LM Studio.

Tools:
  - gguf_preflight: check a GGUF before loading (integrity + best settings)
  - measure_speed:  measure exact tok/s for the model loaded in LM Studio

Pure Python standard library — no installs. Speaks MCP over stdio
(newline-delimited JSON-RPC), which is what LM Studio expects.

Setup in LM Studio:
  1. Put this file in C:\\AI-Workspace\\Tools\\ next to gguf-preflight.py
     and tok-speed.py (or set MODEL_TOOLS_DIR to their folder).
  2. LM Studio -> Settings -> MCP -> Add MCP Server:
       Name:    model-tools
       Command: python
       Args:    C:\\AI-Workspace\\Tools\\model-tools-mcp.py
  3. Restart LM Studio. In chat, ask the model to "check this model"
     or "measure the speed" and it will call these tools.

Requires Python 3.8+ with "Add to PATH" (python.org installer).
The scripts it wraps are gguf-preflight.py and tok-speed.py — if they
are missing, the tools report that instead of crashing.

v1.1.5: measure_speed now calls tok-speed.py with timeout=60 (a healthy
150-token run finishes in ~10-20 s) and, on timeout, returns a clear
error telling the model the API returned no tokens, the server is up but
the model is not generating, to restart the Local Server instead of
retrying. extract_speed_result now tells the model to show the ENTIRE
speed report exactly as written (emojis, columns, comparison, graph).
v1.1.4: measure_speed subprocess timeout cut to 60 s with the clear
timeout error above (was 900 s, so LM Studio timed the call out with
MCP error -32001 and the model retried in a loop).
v1.1.3: gguf_preflight description hardened — the tool now returns the
FULL pre-flight report (file check, integrity, model, VRAM math, KV table,
all three profiles) as ONE pre-formatted block; reproduce the WHOLE block
exactly as printed, from the header to the footer; do not show only the
profiles and do not summarize.
v1.1.2: gguf_preflight description hardened — the tool now returns the
three profiles as ONE pre-formatted block; reproduce the whole block
exactly as printed, character for character; do not reformat it into
headers, tables, or lists and do not show only the recommended profile.
v1.1.1: gguf_preflight description hardened — report ALL THREE load
profiles in full, in separate sections, exactly as printed; do not show
only the recommended profile and do not summarize.
"""

import json
import os
import subprocess
import sys

SERVER_NAME = "model-tools"
SERVER_VERSION = "1.1.6"
PROTOCOL_VERSION = "2024-11-05"

# Folder holding gguf-preflight.py and tok-speed.py.
# 1) MODEL_TOOLS_DIR env var, 2) folder this file lives in,
# 3) C:\AI-Workspace\Tools (the default on Arin's PC).
TOOLS_DIR = (
    os.environ.get("MODEL_TOOLS_DIR")
    or os.path.dirname(os.path.abspath(__file__))
    or r"C:\AI-Workspace\Tools"
)

# Local API server URL for measure_speed.
# LM Studio uses http://localhost:1234, Bionic uses http://localhost:1235.
# Set MODEL_TOOLS_SERVER in the MCP host config to point at the right one.
# Default is LM Studio (localhost:1234) so existing LM Studio setups keep working.
API_SERVER = os.environ.get("MODEL_TOOLS_SERVER") or "http://localhost:1234"

TOOLS = [
    {
        "name": "gguf_preflight",
        "description": (
            "Check a GGUF model file before loading it in LM Studio. "
            "Verifies the file is a valid, uncorrupted GGUF and returns the "
            "FULL pre-flight report for this machine — file check, integrity "
            "check, model details, VRAM math, KV cache table, and THREE load "
            "profiles — A Safe, B Optimal (recommended), C Max — as ONE "
            "pre-formatted block with emojis, aligned columns, and a "
            "black-screen warning for going above Max. Use whenever the user "
            "asks whether a model will load, crash, or fit, or gives a "
            ".gguf path. "
            "Reproduce the WHOLE block EXACTLY as printed, character for "
            "character, from the header to the footer — including the emojis, "
            "the columns, and the separators. Do NOT show only the profiles. "
            "Do NOT summarize or condense. Do not re-calculate, re-derive, or "
            "second-guess the settings it prints — the numbers in the output "
            "are the answer."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "model_path": {
                    "type": "string",
                    "description": "Full path to the .gguf file to check, e.g. C:\\Users\\Arin-Mn\\.lmstudio\\models\\unsloth\\Qwen3.8-27B-GGUF\\UD-Q4_K_M.gguf",
                }
            },
            "required": ["model_path"],
        },
    },
    {
        "name": "measure_speed",
        "description": (
            "Measure exact tokens per second for the model currently loaded in "
            "the host app, through the host's local API (LM Studio on "
            "localhost:1234, Bionic on localhost:1235 — set MODEL_TOOLS_SERVER "
            "in the MCP host config to point at the right one). "
            "Call this tool the moment the user asks for speed, tok/s, or a "
            "benchmark — do not answer from your own knowledge first. "
            "The tool runs the real measurement and returns a professional "
            "speed report — the numbers, a comparison to the previous run of "
            "the same model, and a bar graph — as ONE pre-formatted block. "
            "Show the ENTIRE report EXACTLY as printed, character for "
            "character, in one code block — including the emojis, the columns, "
            "the comparison, and the graph. Do NOT reformat it, do NOT "
            "summarize it, and do NOT drop any section. "
            "REPORT THE 'Tokens per second' VALUE EXACTLY AS RETURNED. "
            "Do not estimate it, do not calculate it yourself, do not round "
            "it from the generated text, and do not do any extra work after "
            "the tool returns — the number in the tool output IS the answer. "
            "Requires the host app open with a model loaded and the local "
            "server running."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "Prompt to measure. Defaults to the standard test: 'write me a 300 world long paragraph about AI impact in future!'",
                }
            },
            "required": [],
        },
    },
]


def find_script(script_name):
    """Find a wrapped script. Tries several layouts so the server works
    whether the scripts sit next to it or in their own subfolders."""
    subfolder = {
        "gguf-preflight.py": "gguf-preflight",
        "tok-speed.py": "tok-speed",
    }.get(script_name, "")
    candidates = []
    for base in (TOOLS_DIR, os.path.dirname(os.path.abspath(__file__))):
        candidates.append(os.path.join(base, script_name))
        if subfolder:
            candidates.append(os.path.join(base, subfolder, script_name))
    # Last resort: the default tools folder on Arin's PC.
    candidates.append(os.path.join(r"C:\AI-Workspace\Tools", script_name))
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def extract_speed_result(output):
    """Return only the RESULT block from tok-speed.py output.

    The full output includes the model's generated paragraph, which gives
    the calling model text to chew on and second-guess. The RESULT block
    is the measurement — the professional speed report with the numbers,
    the comparison to the previous run, and the bar graph. Return the
    WHOLE block exactly as printed, plus the instruction to show it
    exactly and to report the tok/s number exactly.
    """
    marker = "--- RESULT ---"
    start = output.find(marker)
    if start == -1:
        return output
    end = output.find("--- RESPONSE", start)
    result = output[start:end if end != -1 else None].strip()
    return (
        result
        + "\n\nShow the ENTIRE report above EXACTLY as written, character for "
        "character, in one code block — including the emojis, the columns, "
        "the comparison, and the graph. Do not reformat it, do not summarize "
        "it, and do not drop any section. "
        "Report the 'Tokens per second' value above exactly as shown. "
        "Do not estimate, calculate, or round it yourself."
    )


def run_script(script_name, args, timeout=900):
    """Run one of the wrapped scripts, return (ok, output)."""
    path = find_script(script_name)
    if not path:
        return False, (
            f"ERROR: {script_name} not found.\n"
            "Looked in: " + TOOLS_DIR + " (and its gguf-preflight / tok-speed subfolders).\n"
            "Put the script in that folder (it is part of the model-tools skill) "
            "and call the tool again."
        )
    try:
        proc = subprocess.run(
            [sys.executable, path] + args,
            capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return False, f"ERROR: {script_name} timed out after {timeout}s."
    except OSError as e:
        return False, f"ERROR: could not run {script_name}: {e}"
    out = (proc.stdout or "") + (proc.stderr or "")
    return proc.returncode == 0, out.strip() or "(no output)"


def handle_request(msg):
    """Handle one JSON-RPC request, return the response dict (or None)."""
    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "notifications/initialized":
        return None  # notification, no response
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "gguf_preflight":
            model_path = args.get("model_path", "")
            if not model_path:
                text, is_error = "ERROR: model_path is required.", True
            else:
                ok, text = run_script("gguf-preflight.py", [model_path])
                is_error = not ok
        elif name == "measure_speed":
            prompt = args.get("prompt")
            # Point tok-speed.py at the host's local API. API_SERVER comes
            # from MODEL_TOOLS_SERVER (LM Studio 1234 by default, Bionic 1235
            # when the host config sets it) — so this server works in both.
            cmd_args = ["--server", API_SERVER] + ([prompt] if prompt else [])
            # 60 s is ample headroom (a healthy 150-token run finishes in
            # ~10-20 s). The old 900 s wait meant LM Studio timed the call
            # out (MCP error -32001) and the model retried in a loop.
            ok, text = run_script("tok-speed.py", cmd_args, timeout=60)
            if ok:
                text = extract_speed_result(text)
            elif "timed out" in text:
                # The API accepted the request but returned no tokens.
                # Say so plainly and tell the model what to do — and NOT
                # to keep retrying — instead of leaving it to guess.
                text = (
                    "ERROR: measure_speed timed out after 60 s — the local "
                    "API accepted the request but returned no tokens. "
                    "The server is up and a model is loaded, but the model is "
                    "not generating through the API. Restart the host's local "
                    "server and try once more. Do NOT keep retrying the tool "
                    "in a loop."
                )
            is_error = not ok
        else:
            text, is_error = f"ERROR: unknown tool '{name}'.", True
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": text}],
                "isError": is_error,
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    # Unknown method: standard JSON-RPC error.
    if req_id is not None:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }
    return None


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        try:
            resp = handle_request(msg)
        except Exception as e:  # never die on a bad request
            resp = {
                "jsonrpc": "2.0",
                "id": msg.get("id"),
                "error": {"code": -32603, "message": str(e)},
            } if msg.get("id") is not None else None
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
