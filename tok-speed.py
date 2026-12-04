#!/usr/bin/env python3
"""
tok-speed.py — Measure exact tokens/sec for the model loaded in LM Studio.

Calls LM Studio's local API (http://localhost:1234), sends a prompt, and
prints the real numbers: prompt tokens, completion tokens, time to first
token, total time, and tokens/sec. No guessing, no missing stats line.

v1.3: time-to-first-token now counts the FIRST token of ANY kind — answer
text, reasoning text (reasoning_content / reasoning), or a full message —
because a reasoning model like TwIL-8B streams its thinking tokens first
and v1.2 only watched delta.content, so TTFT sometimes came back "n/a".
v1.2: the RESULT block is now a professional one-block report — emojis,
aligned columns, and a comparison to the previous run (same model) with
a bar graph. Each run is saved to tok-speed-history.json next to this
script so the next run can compare. The report ships as ONE pre-formatted
block; the calling model must reproduce it exactly, character for
character, and report the 'Tokens per second' value exactly as shown.

Usage:
    python tok-speed.py
        Uses the standard test prompt (300-word AI impact paragraph).

    python tok-speed.py "your prompt here"
        Measures that prompt instead.

    python tok-speed.py --prompt "text" --model "model-id" --server http://localhost:1234
        Full options. --model defaults to whatever is loaded.

Requirements:
    - LM Studio open with a model loaded.
    - LM Studio local server running (Local Server in the left sidebar
      -> on/off switch; it starts automatically when a model is loaded).
    - Python 3 only, standard library, no installs.

Exit codes: 0 = measured OK, 1 = could not reach LM Studio or no model.
"""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

VERSION = "1.3"
DEFAULT_PROMPT = "write me a 300 world long paragraph about AI impact in future!"
DEFAULT_SERVER = "http://localhost:1234"
# v1.1: cap the measured generation at 150 tokens. The full 300-word
# paragraph (~400 tokens) takes 30-60 s on Qwen3.8-27B and LM Studio's
# MCP client times the tool call out (MCP error -32001) before it
# finishes. 150 tokens is a real, stable tok/s sample and finishes in
# ~10-20 s even on the slowest model. Use --max-tokens 0 for no cap
# (direct runs only; the MCP tool always uses the cap).
MAX_TOKENS = 150

# History: one JSON list next to this script, so the next run can
# compare to the previous run of the same model.
HISTORY_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "tok-speed-history.json"
)
HISTORY_KEEP = 20
BAR_WIDTH = 20


def get_loaded_model(server):
    """Ask LM Studio which model is loaded. Returns its id, or None."""
    url = server.rstrip("/") + "/v1/models"
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            data = json.load(r)
    except urllib.error.URLError as e:
        print(f"ERROR: cannot reach LM Studio at {server} ({e}).")
        print("  Make sure LM Studio is open and the local server is running")
        print("  (Local Server in the left sidebar -> on/off switch).")
        return None
    models = data.get("data", [])
    if not models:
        print("ERROR: LM Studio server is up but no model is loaded.")
        print("  Load a model in LM Studio first, then run this again.")
        return None
    return models[0].get("id")


def measure(server, model, prompt, max_tokens=MAX_TOKENS):
    """Send one chat completion (streaming) and measure it."""
    url = server.rstrip("/") + "/v1/chat/completions"
    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 1.0,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    if max_tokens:
        body["max_tokens"] = max_tokens
    body = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url, data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.perf_counter()
    first_token_at = None
    text_parts = []
    usage = None
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            for raw in r:
                line = raw.decode("utf-8", errors="replace").strip()
                if not line.startswith("data:"):
                    continue
                payload = line[5:].strip()
                if payload == "[DONE]":
                    break
                try:
                    chunk = json.loads(payload)
                except json.JSONDecodeError:
                    continue
                if chunk.get("usage"):
                    usage = chunk["usage"]
                choices = chunk.get("choices", [])
                if not choices:
                    continue
                choice = choices[0]
                delta = choice.get("delta", {}) or {}
                # A token can arrive as answer text, reasoning text, or
                # (for non-streaming-shaped replies) a full message.
                # Count the FIRST token of ANY kind — that is when the
                # model actually started generating. v1.2 only watched
                # delta.content, so a reasoning model that streams its
                # thinking first left TTFT as "n/a".
                token_text = (
                    delta.get("content")
                    or delta.get("reasoning_content")
                    or delta.get("reasoning")
                    or (choice.get("message") or {}).get("content")
                )
                if token_text:
                    if first_token_at is None:
                        first_token_at = time.perf_counter()
                    text_parts.append(token_text)
    except urllib.error.URLError as e:
        print(f"ERROR: request to LM Studio failed ({e}).")
        return None
    t1 = time.perf_counter()

    text = "".join(text_parts)
    total_s = t1 - t0
    ttft_s = (first_token_at - t0) if first_token_at is not None else None

    if usage and usage.get("completion_tokens"):
        prompt_tokens = usage.get("prompt_tokens", 0)
        completion_tokens = usage["completion_tokens"]
    else:
        # Fallback: LM Studio did not return usage. Estimate ~1.33 tokens/word.
        completion_tokens = max(1, round(len(text.split()) * 1.33))
        prompt_tokens = max(1, round(len(prompt.split()) * 1.33))
        print("  (note: server did not return token counts; tokens are estimated)")

    return {
        "model": model,
        "prompt": prompt,
        "text": text,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_s": total_s,
        "ttft_s": ttft_s,
    }


def load_history():
    """Load the saved runs (a JSON list), or [] if none/corrupt."""
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return data
    except (OSError, json.JSONDecodeError):
        pass
    return []


def save_history(history):
    """Save the runs (keep the newest HISTORY_KEEP). Never break the run."""
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history[-HISTORY_KEEP:], f, indent=2)
    except OSError:
        pass


def bar(value, max_value, width=BAR_WIDTH):
    """One bar of the speed graph, scaled to the fastest run."""
    if max_value <= 0 or value <= 0:
        return ""
    n = max(1, round(value / max_value * width))
    return "█" * n


def _fmt_ttft(ttft_s):
    return f"{ttft_s:.2f} s" if ttft_s is not None else "n/a"


def build_report(res, tok_s, prev):
    """The professional one-block report: numbers, comparison, graph.

    Plain-text aligned columns, emojis inside, zero Markdown table pipes.
    The calling model must reproduce this block exactly, character for
    character — it is the answer, not a draft to reformat.
    """
    lines = []
    lines.append(f"⚡ SPEED TEST — {res['model']}")
    lines.append("=" * 60)
    lines.append(f"  Prompt tokens:       {res['prompt_tokens']}")
    lines.append(f"  Completion tokens:   {res['completion_tokens']}")
    lines.append(f"  Total time:          {res['total_s']:.2f} s")
    lines.append(f"  Time to 1st token:   {_fmt_ttft(res['ttft_s'])}")
    lines.append(f"  Tokens per second:   {tok_s:.2f} tok/s")
    lines.append("-" * 60)
    lines.append("📊 COMPARED TO PREVIOUS RUN")
    if prev:
        prev_tok = prev["tok_s"]
        delta = tok_s - prev_tok
        pct = (delta / prev_tok * 100) if prev_tok else 0.0
        if delta > 0.005:
            verdict = "🚀 Faster!"
        elif delta < -0.005:
            verdict = "🐢 Slower"
        else:
            verdict = "➡️ About the same"
        lines.append(
            f"  Previous:  {prev_tok:.2f} tok/s   "
            f"({prev['total_s']:.2f} s total, {_fmt_ttft(prev.get('ttft_s'))} to 1st token)"
        )
        lines.append(
            f"  Now:       {tok_s:.2f} tok/s   "
            f"({res['total_s']:.2f} s total, {_fmt_ttft(res['ttft_s'])} to 1st token)"
        )
        lines.append(f"  Change:    {delta:+.2f} tok/s   ({pct:+.1f}%)  {verdict}")
        lines.append("")
        lines.append("  Speed graph (tok/s):")
        mx = max(prev_tok, tok_s)
        lines.append(f"  Previous  {bar(prev_tok, mx):<{BAR_WIDTH}} {prev_tok:.2f}")
        lines.append(f"  Now       {bar(tok_s, mx):<{BAR_WIDTH}} {tok_s:.2f}")
    else:
        lines.append("  No previous run yet — this is the first measurement.")
    lines.append("=" * 60)
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Measure tok/s for the LM Studio model.")
    ap.add_argument("prompt", nargs="?", default=DEFAULT_PROMPT,
                    help="Prompt to measure (default: standard 300-word test).")
    ap.add_argument("--server", default=DEFAULT_SERVER,
                    help="LM Studio server URL (default: http://localhost:1234).")
    ap.add_argument("--model", default=None,
                    help="Model id (default: whatever LM Studio has loaded).")
    ap.add_argument("--max-tokens", type=int, default=MAX_TOKENS,
                    help=f"Cap the measured generation (default {MAX_TOKENS}; 0 = no cap).")
    args = ap.parse_args()

    model = args.model or get_loaded_model(args.server)
    if not model:
        sys.exit(1)

    print("=" * 64)
    print("TOK/S MEASUREMENT — LM Studio local API")
    print("=" * 64)
    print(f"Server: {args.server}")
    print(f"Model:  {model}")
    print(f"Prompt: {args.prompt[:80]}{'...' if len(args.prompt) > 80 else ''}")
    print()

    res = measure(args.server, model, args.prompt, args.max_tokens)
    if res is None:
        sys.exit(1)

    tok_s = res["completion_tokens"] / res["total_s"] if res["total_s"] > 0 else 0

    # Previous run of the SAME model, newest first.
    history = load_history()
    prev = None
    for entry in reversed(history):
        if entry.get("model") == model:
            prev = entry
            break

    print("--- RESULT ----------------------------------------------------")
    print(build_report(res, tok_s, prev))
    print()
    print("--- RESPONSE (first 500 chars) --------------------------------")
    print(res["text"][:500])
    print("=" * 64)

    # Record this run for the next comparison.
    history.append({
        "ts": datetime.now(timezone.utc).isoformat(),
        "model": model,
        "prompt_tokens": res["prompt_tokens"],
        "completion_tokens": res["completion_tokens"],
        "total_s": round(res["total_s"], 2),
        "ttft_s": round(res["ttft_s"], 2) if res["ttft_s"] is not None else None,
        "tok_s": round(tok_s, 2),
    })
    save_history(history)


if __name__ == "__main__":
    main()
