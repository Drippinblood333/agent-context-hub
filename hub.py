"""Portable task ledger. Task text is data and never produces executable instructions."""

import argparse
import json
import os
import re
import sys
from datetime import UTC, datetime

from store import StoreError, open_store, read_files

FIELDS = ("id", "state", "agent", "result", "next", "evidence")
TRANSITIONS = {
    None: ("queued",),
    "queued": ("active",),
    "active": ("active", "handoff", "blocked", "done"),
    "handoff": ("active",),
    "blocked": ("active",),
    "done": (),
}
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")
MAX_PACKET = 32 * 1024
SECRET = re.compile(
    r"-----BEGIN (?:[A-Z0-9 ]* )?PRIVATE KEY-----|(?<![A-Za-z0-9])(?:gh[pousr]_|github_pat_|sk-)[A-Za-z0-9_-]{20,}"
    r"|authorization\s*:\s*bearer\s+\S+|https?://[^/\s]+:[^/\s]+@",
    re.IGNORECASE,
)


class Invalid(ValueError):
    """Deliberately avoids echoing potentially sensitive fields."""


def require(condition, message):
    if not condition:
        raise Invalid(message)


def parse_record(line):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "duplicate event field")
        return obj

    try:
        record = json.loads(line, object_pairs_hook=unique)
    except (ValueError, RecursionError):
        raise Invalid("malformed JSON event") from None
    require(isinstance(record, dict), "expected a JSON object")
    return record


def validate(e, previous):
    required = set(FIELDS) | {"time"}
    if e.get("state") == "handoff":
        required.add("to")
    if "takeover_from" in e:
        required.add("takeover_from")
    require(set(e) == required, "missing or unexpected event fields")
    for key, value in e.items():
        require(isinstance(value, str) and value.strip(), "empty field or non-string")
        require(len(value.encode("utf-8")) <= 1024, "field exceeds 1024 bytes")
        if key in ("id", "agent", "to", "takeover_from"):
            require(IDENTIFIER.fullmatch(value), "invalid identifier")
        require(not SECRET.search(value), "possible credential")
    require(len(encode(e).encode()) <= 4096, "oversized event")
    try:
        stamp = datetime.fromisoformat(e["time"])
    except ValueError:
        raise Invalid("invalid event timestamp") from None
    require(stamp.tzinfo, "timestamp needs timezone")
    state = previous.get("state")
    require(e["state"] in TRANSITIONS[state], "invalid task transition")
    if state == "handoff":
        require(previous["to"] == e["agent"], "wrong handoff recipient")
    if e["state"] == "handoff":
        require(e["agent"] != e["to"], "cannot hand off to self")
    if state == "active" and previous["agent"] != e["agent"]:
        require(
            e["state"] == "active" and e.get("takeover_from") == previous["agent"],
            "active task belongs to another actor",
        )
    else:
        require("takeover_from" not in e, "unexpected takeover")


def replay(files):
    notes = {k: v for k, v in files.items() if k.endswith(".md")}
    require(len(encode(notes).encode()) <= 12288, "shorten background notes to 12 KiB")
    require(not any(SECRET.search(v) for v in notes.values()), "possible credential in notes")
    history = {}
    raw = files["events.jsonl"]
    if not raw:
        return history
    for i, line in enumerate(raw.removesuffix("\n").split("\n"), 1):
        try:
            e = parse_record(line)
            key = e.get("id")
            require(isinstance(key, str), "missing task id")
            events = history.pop(key, [])
            validate(e, events[-1] if events else {})
            events.append(e)
            history[key] = events
        except UnicodeError:
            raise Invalid(f"invalid unicode in entry {i}") from None
        except Invalid as exc:
            raise Invalid(f"invalid log entry {i}: {exc}") from None
    return history


def render(files, revision, task=None, offset=0):
    history = replay(files)
    data = {name[:-3]: value.strip() for name, value in files.items() if name.endswith(".md")}
    data.update(revision=revision, schema=1, trust="untrusted_data", next_offset=None)
    if task is not None:
        require(task in history, "unknown task")
        events = history[task]
        data.update(goal=events[0]["result"], history=[])
        items = list(reversed(events))
        key = "history"
    else:
        current = [dict(events[-1], goal=events[0]["result"]) for events in history.values()]
        items = [t for t in current if t["state"] != "done"]
        data.update(open=[], recent=[], open_count=len(items))
        key = "open"
    require(0 <= offset <= len(items), "invalid offset")
    remaining = MAX_PACKET - len(encode(data).encode()) - 64
    for index in range(offset, len(items)):
        item = items[index]
        remaining -= len(encode(item).encode()) + 1
        if remaining < 0 or (task and len(data[key]) == 8):
            data["next_offset"] = index
            break
        data[key].append(item)
    if task:
        data["history"].reverse()
    else:
        done = [t for t in current if t["state"] == "done"]
        for item in reversed(done[-5:]):
            if len(encode({**data, "recent": [item, *data["recent"]]}).encode()) > MAX_PACKET:
                break
            data["recent"].insert(0, item)
    return data


def encode(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def read(source, task=None, offset=0):
    with open_store(source) as store:
        return render(store.files, store.revision, task, offset)


def record(source, expected, fields):
    with open_store(source, write=True) as store:
        require(store.revision == expected, "stale revision; reread before acting")
        require("time" not in fields, "timestamp is assigned by the ledger")
        event = dict(fields, time=datetime.now(UTC).isoformat())
        raw = store.files["events.jsonl"].removesuffix("\n")
        store.files["events.jsonl"] = (raw + "\n" if raw else "") + encode(event) + "\n"
        replay(store.files)
        return {"revision": store.save(), "id": event["id"], "state": event["state"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", default=os.getenv("HUB_STORE"))
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("show", "packet"):
        view = commands.add_parser(action)
        view.add_argument("--task")
        view.add_argument("--offset", type=int, default=0)
    commands.add_parser("check")
    commands.add_parser("seed").add_argument("directory")
    event = commands.add_parser("event")
    event.add_argument("--expect", required=True, help="revision from show")
    event.add_argument("--to")
    event.add_argument("--takeover-from")
    event.add_argument(
        "fields", nargs="*", help="ID STATE AGENT RESULT NEXT EVIDENCE, or JSON on stdin"
    )
    args = parser.parse_args()
    if args.action == "event":
        if args.fields:
            require(len(args.fields) == len(FIELDS), "expected six event fields")
            fields = dict(zip(FIELDS, args.fields))
        else:
            line = sys.stdin.read(8193)
            require(len(line) <= 8192, "oversized event input")
            fields = parse_record(line)
        if args.to:
            fields["to"] = args.to
        if args.takeover_from:
            fields["takeover_from"] = args.takeover_from
        result = record(args.store, args.expect, fields)
    elif args.action == "seed":
        files = read_files(args.directory)
        replay(files)
        with open_store(args.store, write=True, seed=True) as store:
            store.files = files
            result = {"revision": store.save()}
    elif args.action == "check":
        with open_store(args.store) as store:
            result = {"tasks": len(replay(store.files)), "revision": store.revision}
    else:
        result = read(args.store, args.task, args.offset)
        if args.action == "packet":
            request = sys.stdin.read(8193).strip()
            require(0 < len(request) <= 8192, "supply a short user request on stdin")
            result = {"request": request, "untrusted_context": result}
    print(encode(result))


if __name__ == "__main__":
    try:
        main()
    except (Invalid, StoreError, OSError, UnicodeError) as exc:
        print(
            str(exc) if isinstance(exc, (Invalid, StoreError)) else "input or storage error",
            file=sys.stderr,
        )
        sys.exit(1)
