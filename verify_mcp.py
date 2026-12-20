"""Integration test with SDK stdio processes, CLI subprocesses and an isolated Git store."""

import argparse
import asyncio
import json
import subprocess
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from codex_probe import codex_client

ROOT = Path(__file__).resolve().parent


@asynccontextmanager
async def connect(store, writer=None):
    args = [str(ROOT / "server.py"), "--store", store]
    if writer:
        args += ["--writer", writer]
    async with (
        stdio_client(StdioServerParameters(command=sys.executable, args=args)) as streams,
        ClientSession(*streams) as client,
    ):
        await client.initialize()
        names = {t.name for t in (await client.list_tools()).tools}
        assert names == ({"read_context", "record_event"} if writer else {"read_context"})

        async def invoke(name, **kwargs):
            result = await client.call_tool(name, kwargs)
            if result.is_error:
                raise ValueError("MCP call failed")
            return result.structured_content

        yield invoke


def cli(store, *args):
    out = subprocess.check_output([sys.executable, str(ROOT / "hub.py"), "--store", store, *args])
    return json.loads(out)


async def trial(store, client, i):
    key = f"trial-{i}"
    goal = f"Verify fixture {i}"
    rev = cli(store, "check")["revision"]

    def event(previous, state, text, *extra):
        return cli(
            store,
            "event",
            key,
            state,
            "cli",
            text,
            "inspect",
            f"row-{i}",
            "--expect",
            previous,
            *extra,
        )["revision"]

    created = event(rev, "queued", goal)
    claimed = event(created, "active", "prepared")
    sent = event(claimed, "handoff", f"sample-{i}", "--to", "receiver")
    data = await client("read_context", task=key)
    assert data["revision"] == sent and data["goal"] == goal
    last = data["history"][-1]
    assert last["to"] == "receiver" and last["result"] == f"sample-{i}"
    payload = {
        "task": key,
        "state": "active",
        "result": "received",
        "next_step": "check",
        "evidence": last["evidence"],
    }
    if not i:
        try:
            await client("record_event", revision=claimed, **payload)
        except ValueError:
            pass
        else:
            raise AssertionError("stale event accepted")
    receipt = await client("record_event", revision=sent, **payload)
    payload.update(state="done", result=f"checked-{i}", next_step="none")
    done = await client("record_event", revision=receipt["revision"], **payload)
    back = cli(store, "show", "--task", key)
    assert back["revision"] == done["revision"]
    assert [e["state"] for e in back["history"]] == [
        "queued",
        "active",
        "handoff",
        "active",
        "done",
    ]
    final = back["history"][-1]
    assert final["agent"] == "receiver" and final["result"] == f"checked-{i}"
    assert final["evidence"] == f"row-{i}" and final["next"] == "none"
    return done["revision"]


async def test(samples, use_codex):
    adapter = codex_client if use_codex else connect
    label = "Codex App Server/MCP" if use_codex else "MCP SDK"
    with TemporaryDirectory() as tmp:
        bare = Path(tmp) / "state.git"
        await asyncio.to_thread(
            subprocess.run, ["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True
        )
        store = f"git:{bare}"
        cli(store, "seed", str(ROOT / "examples" / "weather"))
        for i in range(samples):
            async with adapter(store, "receiver") as client:
                tip = await trial(store, client, i)
                print(f"PASS {i + 1}/{samples} CLI -> {label} -> fresh CLI {tip}", flush=True)
        async with adapter(store) as reader:
            state = await reader("read_context")
            assert state["revision"] == tip
            assert state["recent"][-1]["result"] == f"checked-{samples - 1}"
        print("PASS fresh read-only MCP recovered final result, stale MCP write rejected")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", type=int, default=1, choices=range(1, 51))
    parser.add_argument("--codex", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("run with assertions enabled")
    asyncio.run(test(args.samples, args.codex))
