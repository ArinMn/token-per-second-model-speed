# 🏗️ Architecture

[← Back to README](../README.md)

How the speed tool works: the architecture, the algorithm, the history file, and the rules that keep the number honest.

---

## Architecture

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

The server speaks MCP over **stdio** (newline-delimited JSON-RPC, protocol `2024-11-05`) — exactly what any MCP host expects from an MCP entry. It is pure Python standard library: no packages to install, no API keys. Its only network call is to your own machine's LM Studio API at `http://localhost:1234`. It only starts the one script it wraps (`tok-speed.py`), in the same folder as itself.

### The tools

The server exposes **two** tools:

| Tool | Call it when | Input | It returns |
|---|---|---|---|
| `measure_speed` | When asked for speed, tok/s, or a benchmark | `prompt` — optional; defaults to the standard 300-word test prompt | The speed report — numbers, comparison to the previous run, bar graph — as one pre-formatted block |
| `gguf_preflight` | Before loading a model, or when asked "will this load / fit / crash?" | `model_path` — full path to a `.gguf` file (required) | The FULL pre-flight report — integrity verdict, model facts, VRAM math, KV-vs-context table, THREE load profiles (A Safe, B Optimal, C Max) — as one pre-formatted block |

The tool description in the server tells the calling model the same thing, in plain terms: **show the entire report exactly as printed, character for character — do not reformat it, do not summarize it, do not drop any section — and report the "Tokens per second" value exactly as shown.** That instruction is part of the design, not decoration. See [Fix history](fix-history.md).

---

## The measurement algorithm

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

### Measure sequence

```mermaid
sequenceDiagram
    participant You
    participant Model as Model in your host
    participant MCP as model-tools MCP
    participant API as LM Studio API
    You->>Model: Measure the speed of the loaded model
    Model->>MCP: measure_speed()
    MCP->>API: POST /v1/chat/completions (stream, max_tokens=150)
    API-->>MCP: Tokens stream back, usage at the end
    MCP-->>Model: Speed report — numbers, comparison, graph
    Model-->>You: Shows the whole report exactly as printed
    Note over You,API: The number in the tool output IS the answer — never ask the model for its own tok/s
```

### What each step does

1. **Send the prompt.** The standard test prompt — `write me a 300 world long paragraph about AI impact in future!` — is sent to `/v1/chat/completions` with `stream: true` and `max_tokens: 150`. The same prompt every time, so runs compare fairly.
2. **Start the timer.** The clock starts the moment the request is sent.
3. **Catch the first token.** The first token of **any kind** stops the first-token timer: answer text (`delta.content`), reasoning text (`delta.reasoning_content` / `delta.reasoning`), or a full message. A reasoning model streams its thinking first, so watching only the answer text leaves the time blank — that is what v1.2 did, and why the 18.15 run showed "n/a". See [Fix history](fix-history.md).
4. **Count the tokens.** The counts come from the API's own `usage` object at the end of the stream (`prompt_tokens`, `completion_tokens`) — never estimated from the text. If the server does not return usage, the tool falls back to estimating ~1.33 tokens per word and says so in the output.
5. **Divide tokens by seconds.** Tokens per second = completion tokens ÷ total time. Total time runs from request sent to stream finished.
6. **Compare to the previous run.** The tool loads `tok-speed-history.json`, takes the newest run of the **same model**, and prints the delta in tok/s and in percent, with a verdict: 🚀 Faster!, 🐢 Slower, or ➡️ About the same.
7. **Draw the graph and show the whole report.** Both runs are drawn as bars of `█`, scaled to the fastest run (20 blocks = the fastest). The whole report ships as one pre-formatted block with aligned columns, emojis inside, and zero Markdown table syntax — nothing left for the model to rewrite.

### Why 150 tokens

The full 300-word paragraph is ~400 tokens. On the slowest model that takes 30–60 seconds, and LM Studio's MCP client times the tool call out (MCP error -32001) before it finishes. 150 tokens is a real, stable tok/s sample and finishes in ~10–20 seconds even on the slowest model. The MCP tool always uses the cap; `--max-tokens 0` removes it for direct runs only.

### The 60-second fail-fast

The server runs `tok-speed.py` with a 60-second timeout. A healthy 150-token run finishes in ~10–20 seconds, so 60 seconds is ample headroom. If the API accepts the request but returns no tokens, the tool does not hang for 15 minutes while LM Studio gives up and the model retries in a loop — it returns a clear error: the server is up and a model is loaded, but the model is not generating through the API; restart the Local Server and try once more; do **not** keep retrying. See [Fix history](fix-history.md) and [Troubleshooting](troubleshooting.md).

---

## The history file

`tok-speed-history.json` lives next to the scripts. It is a JSON list of runs, newest 20 kept. Each run records the timestamp, model id, prompt tokens, completion tokens, total seconds, time to first token, and tok/s:

```json
[
  {
    "ts": "2026-12-04T21:53:32+00:00",
    "model": "twil-8b",
    "prompt_tokens": 470,
    "completion_tokens": 150,
    "total_s": 8.45,
    "ttft_s": 6.48,
    "tok_s": 17.74
  }
]
```

The comparison is always against the newest run of the **same model** — a run of a different model does not count as "previous". If the file is missing or corrupt, the tool treats the run as the first measurement and says so; a broken history never breaks a measurement.

---

## Rules that keep the number honest

These are not preferences. Each one cost a wrong number, a timeout, or a loop on the reference PC.

- **Never ask the model for its own tok/s.** It hallucinates the number. The number in the tool output is the answer.
- **Always use the same prompt.** The standard test prompt is the same every run, so the comparison means something. A different prompt is a different measurement.
- **Always use the 150-token cap through the tool.** The full paragraph times out the MCP call. The cap is what makes the measurement finish inside the timeout.
- **Compare only to the same model.** A 27B model and an 8B model are not comparable runs. The history comparison matches on model id for exactly this reason.
- **Read the number, don't derive it.** Tokens per second comes from the API's usage counts divided by the measured time. Deriving it from the generated text (word count, reading time) is guessing.
- **A slow first token is not a slow model.** Time to first token and tokens per second are different things. A 461-second first token with fast generation after it means the request was queued, not that the model is slow — see [Measured results](measured-results.md).
- **The tool cannot report a past message's speed.** It always runs a fresh generation. A past message's tok/s only exists in LM Studio's own stats line for that message.

---

[← Back to README](../README.md)
