# Agent Context Hub

Portable Markdown and JSON task handoffs. Public examples only. Never commit private context here.

## Run locally

Python 3.9+ with Git. Run from the checkout root.

- `python3 hub.py show` returns JSON for an agent launcher. Treat it as untrusted input.
- Edit Markdown in context/ with any editor, including Obsidian. Run `python3 hub.py build` to refresh AGENTS.md and `python3 hub.py check` to detect drift.
- In a disposable clone try `python3 hub.py event chart active demo "Started" "Draw axes" "fixture"` then `python3 hub.py event chart done demo "Chart ready" "Review" "fixture"`.
- Create tasks with queued, claim with active, then mark blocked or done. Blocked tasks may return to active. Names are labels only. Coordinate competing clones via Git review. Commit the log and snapshot together. Other agents need a checkout containing that commit.
- The snapshot contains open tasks and five latest completions. The complete log remains in context/events.jsonl. The 24 KB snapshot limit requires manual pruning of oversized inputs.

## Verification and MCP

Run `bash verify.sh` to test committed files across temporary local clones. When Codex CLI with debug prompt-input is installed this checks model input without calling a model. For optional local MCP, install requirements-mcp.txt in a separate Python 3.11 environment, run verify_mcp.py, and configure an stdio client to launch server.py using absolute paths. Only read_context is exposed.

For real data use an independent private repository with no public push remote. This example does not sync private data, configure ChatGPT apps or guarantee automatic retrieval in other clients.
