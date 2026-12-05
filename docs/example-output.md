# 📋 Example output

[← Back to README](../README.md)

*The full speed report for TwIL-8B on the reference PC (RTX 3070 8 GB, 32 GB RAM), 2026-12-04 14:08 PST.*

## The answer in one line

**18.15 tok/s** — up **+0.41 tok/s (+2.3%) 🚀 Faster!** on the previous 17.74 run. The v1.2 live chat test passed: the model showed this whole report, nothing dropped.

Since v1.2, the tool prints the **entire report as one pre-formatted block** (inside a code fence) — numbers, comparison, bar graph — plus an instruction line telling the calling model to show the whole report exactly as printed. The block is the answer — the model copies it, it does not rewrite it. See [Fix history](fix-history.md) for why it is shaped this way.

---

~~~text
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
~~~

---

## What each line means

| Line | What it is |
|---|---|
| `⚡ SPEED TEST — twil-8b` | The header. The model id is the one LM Studio reported as loaded. |
| `Prompt tokens: 470` | Tokens in the standard test prompt, from the API's own `usage`. |
| `Completion tokens: 150` | Tokens generated, from the API's own `usage`. Always 150 through the tool — the cap. |
| `Total time: 8.26 s` | Request sent to stream finished. |
| `Time to 1st token: n/a` | How long until the first token arrived. "n/a" on this run — see below. |
| `Tokens per second: 18.15 tok/s` | Completion tokens ÷ total time. **This is the answer — report it exactly as shown.** |
| `Previous: 17.74 tok/s` | The newest previous run of the same model, from `tok-speed-history.json`. |
| `Now: 18.15 tok/s` | This run, with its own total time and time to first token. |
| `Change: +0.41 tok/s (+2.3%) 🚀 Faster!` | The delta. 🚀 Faster! / 🐢 Slower / ➡️ About the same. |
| `Speed graph (tok/s)` | Both runs as bars of `█`, scaled so the fastest run is 20 blocks. Here both are nearly the same speed, so both bars are full width — that is correct. |

## Why time to first token is "n/a" here

v1.2 only watched the answer text (`delta.content`) for the first token. TwIL-8B is a reasoning model: it streams its thinking tokens first, so the first token arrived as reasoning text, the timer never saw it, and the time came back "n/a". The speed number itself was unaffected — it comes from the usage counts and the total time.

**v1.3 fixes this.** It counts the first token of any kind — answer text, reasoning text (`reasoning_content` / `reasoning`), or a full message. Verified against a mock server in reasoning-first and plain modes, and live in LM Studio chat 2026-12-04 14:17 PST: 16.06 tok/s, 2.38 s to first token. See [Fix history](fix-history.md).

---

[← Back to README](../README.md)
