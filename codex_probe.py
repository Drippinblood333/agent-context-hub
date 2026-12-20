"""Exercise the official Codex App Server as an MCP client without starting a model turn."""

import asyncio
import json
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


@asynccontextmanager
async def codex_client(store, writer=None):
    """Use an empty home, no inherited credentials, and a non-serving model URL."""
    with TemporaryDirectory() as home:
        args = [str(ROOT / "server.py"), "--store", store]
        if writer:
            args += ["--writer", writer]
        (Path(home) / "config.toml").write_text(
            f"""
check_for_update_on_startup = false
model_provider = "offline"
[model_providers.offline]
name = "No inference"
base_url = "http://127.0.0.1:1/v1"
wire_api = "responses"
[analytics]
enabled = false
[mcp_servers.ledger]
command = {json.dumps(sys.executable)}
args = {json.dumps(args)}
startup_timeout_sec = 20
""",
            encoding="utf8",
        )
        proc = await asyncio.create_subprocess_exec(
            "codex",
            "app-server",
            cwd=home,
            env={"HOME": home, "CODEX_HOME": home, "PATH": os.environ["PATH"]},
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL,
            limit=1024 * 1024,
        )
        counter = 0

        async def rpc(method, **params):
            nonlocal counter
            counter += 1
            request = {"method": method, "params": params}
            if method != "initialized":
                request["id"] = counter
            proc.stdin.write(json.dumps(request).encode() + b"\n")
            await proc.stdin.drain()
            if "id" not in request:
                return
            async with asyncio.timeout(40):
                while line := await proc.stdout.readline():
                    message = json.loads(line)
                    if "method" in message and "id" in message:
                        raise RuntimeError("unexpected server request; no automatic approval")
                    if message.get("id") == counter:
                        if "error" in message:
                            raise RuntimeError(f"Codex rejected {method}")
                        return message["result"]
            raise RuntimeError("App Server closed the connection")

        try:
            await rpc(
                "initialize",
                clientInfo={"name": "ledger_probe", "version": "1"},
                capabilities={"experimentalApi": True},
            )
            await rpc("initialized")
            start = await rpc(
                "thread/start",
                ephemeral=True,
                cwd=home,
                modelProvider="offline",
                sandbox="read-only",
            )
            tid = start["thread"]["id"]
            status = await rpc("mcpServerStatus/list", threadId=tid)
            available = next(item["tools"] for item in status["data"] if item["name"] == "ledger")
            assert set(available) == (
                {"read_context", "record_event"} if writer else {"read_context"}
            )

            async def invoke(name, **args):
                reply = await rpc(
                    "mcpServer/tool/call", threadId=tid, server="ledger", tool=name, arguments=args
                )
                if reply.get("isError"):
                    raise ValueError("MCP call failed")
                return reply["structuredContent"]

            yield invoke
        finally:
            proc.stdin.close()
            try:
                await asyncio.wait_for(proc.wait(), 5)
            except TimeoutError:
                proc.kill()
                await proc.wait()
