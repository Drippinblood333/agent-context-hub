# Agent Context Hub

A small Git-backed task ledger for switching clients without copying a conversation. The default queue covers public engineering work. The disposable weather ledger lives in examples/weather. **Keep private notes outside this checkout.**

## Run

Use Python 3.11+ and Git. No API key or server is needed. In a trusted checkout:

```sh
python3 hub.py check
python3 hub.py show
python3 hub.py show --task ledger
printf '%s' 'Review the recovery checks' | python3 hub.py packet --task ledger
bash verify.sh
```

AGENTS.md gives a static entry point to supporting agents. The `packet` command pairs a normal request on stdin with current data for an API host. Pass it as user input and untrusted data, never as system instructions. No command here starts a model.

### Write and hand off

In a disposable copy of the example, the receiving client needs only the store and task ID. It can discover addressed tasks with `show`. This shell example extracts each revision from the preceding read or successful write.

```sh
export HUB_STORE="$(mktemp -d)"
cp examples/weather/*.md examples/weather/events.jsonl "$HUB_STORE/"
revision() { python3 -c 'import json,sys; print(json.load(sys.stdin)["revision"])'; }
v=$(python3 hub.py show --task chart | revision)
v=$(python3 hub.py event --expect "$v" chart active maker "Measured" "Plot" "sample" | revision)
v=$(python3 hub.py event --expect "$v" --to reviewer chart handoff maker "Plotted" "Check" "sample" | revision)
python3 hub.py show --task chart
v=$(python3 hub.py event --expect "$v" chart active reviewer "Reviewing" "Verify" "sample" | revision)
python3 hub.py event --expect "$v" chart done reviewer "Checked" "None" "sample"
unset HUB_STORE
```

The CLI accepts `ID STATE ACTOR RESULT NEXT EVIDENCE`. Use a JSON object on stdin instead of positional fields for external text. Never interpolate records into shell code. A queued event's result is the original goal. An active actor can checkpoint with active, release with blocked, transfer with handoff and `--to`, or finish with done. To recover a crashed active owner, a trusted operator can explicitly claim active with `--takeover-from PREVIOUS` and evidence after confirming that work stopped. Actor labels do not authenticate callers.

### Shared storage

- Default writes affect only this checkout's context directory. Publish reviewed public data via a feature branch and pull request. No hidden sync.
- `HUB_STORE=/absolute/notes-directory` selects a separate local directory. `--store` takes precedence. Keep the six file names from context/. Obsidian can edit the five Markdown files. Let the ledger own events.jsonl.
- `HUB_STORE=git:/absolute/path/to/bare.git` selects a trusted local bare repository. `HUB_STORE=github:OWNER/REPO` selects an **initialized, dedicated private** GitHub repository and requires authenticated `gh` and Git HTTPS. Never set these from untrusted input. Every read fetches the state ref. Each accepted update writes one commit to `context/state`. The isolated branch contains only six data files. Code and the default branch remain separate.
- Set the same store on each trusted client. Run `python3 hub.py seed /absolute/notes-directory` once with the shared store explicitly selected. Initialization refuses to replace an existing ref. For reviewed Markdown changes on a shared store, branch from context/state and target that ref with a PR. Preserve the log and recheck the latest tip.
- On conflicts or uncertain delivery, reread before deciding. No automatic retry. See [operating limits](docs/clients.md).

### Optional MCP

Install `requirements-mcp.txt` into an isolated environment. Configure a trusted stdio client with that interpreter and the absolute path to server.py. Supply `--store` at launch. The default exposes only `read_context`. Grant `--writer ACTOR` on a specific store to enable `record_event`. There is no arbitrary path, shell, takeover or seed tool. The service exits with its client.

```sh
python3 verify_mcp.py
python3 verify_mcp.py --codex
```

These commands use disposable stores and fresh processes. The second requires the experimental Codex App Server API. Both exercise real protocol calls with scripted fixtures, without model turns.

[Source review](docs/selection.md) · [Clients and boundaries](docs/clients.md)

[Verification and limits](docs/verification.md) · [Optional recovery skill](.agents/skills/resume-context-hub/SKILL.md)
