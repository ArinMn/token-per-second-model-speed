# 🚀 Posting

[← Back to README](../README.md)

*Repo layout and pre-push checklist for this project.*

---

## Repo layout

```text
token-per-second-model-speed/
├── README.md               ← this repo's front page (short, visual)
├── model-tools-mcp.py      ← MCP server v1.1.5 (both tools)
├── tok-speed.py            ← speed measurement v1.3 (150-token cap, history, graph)
├── tok-speed-history.json  ← previous runs (pre-seeded with the 17.74 run)
└── docs/
    ├── install.md          ← full setup, mcp.json, restart rules, command-line use
    ├── architecture.md     ← how it works, the algorithm, history file, rules
    ├── example-output.md   ← the full 18.15 tok/s report
    ├── measured-results.md ← live speeds on the reference PC
    ├── troubleshooting.md  ← every common failure and its exact fix
    ├── fix-history.md      ← v1.1 → v1.3, what broke and why
    └── posting.md          ← this page
```

GitHub renders the Mermaid diagrams, tables, and callouts in these files natively.

---

## Checklist before pushing

| # | Check | Detail |
|---|---|---|
| 1. | Copy the two `.py` files in unchanged | They are the verified versions, byte for byte (`tok-speed.py` 11,889 bytes, `model-tools-mcp.py` 12,843 bytes). Verify with `md5sum` against the sources. |
| 2. | Keep the README short | The detail lives in `docs/`, linked from the README. Do not paste the full troubleshooting table back into the README. |
| 3. | Publish only the `model-tools` entry from `mcp.json` | A full working `mcp.json` contains other servers and, in at least one case on the reference PC, an authorization token in a header. Never commit a full `mcp.json`, a token, or any other credential. |
| 4. | Example user path | Replace the example user path (`<you>`) in the install docs with your own Windows user folder if you are not the reference user — or keep it as the worked example and add your own path alongside. |
| 5. | Re-run the speed tool from the repo copies | One `measure_speed` call in LM Studio chat before announcing the repo. If it returns the full report, the repo copy is good. |
| 6. | tok-speed v1.3 verified live | The "time to first token" fix (first token of any kind) measured 2.38 s on the 2026-12-04 14:17 PST run (16.06 tok/s) and 2.23 s on the 14:23 run (16.02 tok/s). |

Suggested repo description:

```text
MCP tool: measure the real tokens per second of the model loaded in LM Studio — numbers, a comparison to your last run, and a bar graph, in one block the model copies exactly. Works with any MCP host — LM Studio, Bionic, DSH, OpenCode, Claude Desktop. Pure Python stdlib, no installs.
```

Suggested topics: `lm-studio`, `mcp`, `model-context-protocol`, `llm`, `benchmark`, `local-llm`, `tok-per-second`

---

## Limitations

- **Tested on one hardware profile.** The speeds were measured on the reference PC (RTX 3070 8 GB, 32 GB RAM, LM Studio 0.4.30). Your numbers will differ on different hardware — that is the point of measuring. The tool itself is hardware-agnostic: it reads the API's usage counts and a wall-clock timer.
- **Windows + LM Studio first.** Paths, `mcp.json` behavior, the Local Server location, and the timeout figures come from a Windows LM Studio setup. The scripts themselves are plain stdlib Python and use OS-agnostic path handling where the original code does, but that combination is what was verified.
- **The comparison is only as good as the history.** The previous run comes from `tok-speed-history.json`. If the file is deleted, the comparison starts over. If runs of different models are mixed in, the tool still compares only to the same model — but a thin history means a thin comparison.
- **A speed number is a snapshot, not a guarantee.** The same model at a different context length, KV type, or offload split will measure differently. Re-run after changing settings; do not treat one number as the model's permanent speed.
- **No license file is included with the original scripts.** Their headers carry no license statement. Add one to the GitHub repo before inviting reuse, and choose it deliberately rather than assuming one applies. (This repo ships Apache 2.0.)

---

[← Back to README](../README.md)
