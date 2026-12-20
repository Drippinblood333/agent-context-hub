#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 hub.py check
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git clone -q --bare . "$tmp/origin.git"
git clone -q "$tmp/origin.git" "$tmp/a"
cd "$tmp/a"
python3 hub.py event smoke queued A test start fixture
python3 hub.py event smoke active A running test fixture
if python3 hub.py event smoke done B wrong none fixture 2>/dev/null; then exit 1; fi
echo 'PASS rejected other owner'
python3 hub.py event smoke done A recovered-82713 none fixture
git add context AGENTS.md
git -c user.name=Test -c user.email=test@example.invalid commit -qm handoff
git push -q origin HEAD
git clone -q "$tmp/origin.git" "$tmp/b"
cd "$tmp/b"
python3 hub.py check
python3 hub.py show | python3 -c 'import json,sys; assert json.load(sys.stdin)["recent"][-1]["result"]=="recovered-82713"'
echo 'PASS new clone reads handoff'
if command -v codex >/dev/null; then
 codex --version
 codex debug prompt-input ping > "$tmp/input"
 grep -q recovered-82713 "$tmp/input"
 grep -q DEMO-ORBIT-5826 "$tmp/input"
 echo 'PASS Codex prompt contains background and handoff'
fi
echo stale >> context/status.md
if python3 hub.py check; then exit 1; fi
echo 'PASS rejected stale snapshot'
