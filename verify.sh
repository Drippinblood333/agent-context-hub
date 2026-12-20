#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
unset HUB_STORE PYTHONOPTIMIZE
python3 hub.py check
python3 -m unittest -v test_hub
if command -v codex >/dev/null; then
    codex --version
    codex debug prompt-input ping | python3 -c '
import json,sys
prompt = json.dumps(json.load(sys.stdin))
assert "DEMO-ORBIT-5826" in prompt
assert "python3 hub.py show" in prompt
assert "Fixture contains 18 C" not in prompt
print("PASS static Codex startup instructions, no dynamic result in instructions")'
else
    echo "SKIP Codex CLI unavailable"
fi
