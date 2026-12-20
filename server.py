"""Local MCP over stdio. The operator fixes the store and optional writer at launch."""

import argparse
import os

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from hub import IDENTIFIER, Invalid, read, record
from store import StoreError

server = MCPServer("context-ledger", log_level="WARNING")


def invoke(operation, *args):
    try:
        return operation(*args)
    except (Invalid, StoreError) as exc:
        raise ToolError(str(exc)) from None
    except (OSError, UnicodeError):
        raise ToolError("invalid store or inaccessible files") from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", default=os.getenv("HUB_STORE"))
    parser.add_argument("--writer", help="enable updates as one actor on a configured store")
    args = parser.parse_args()
    if args.writer is not None and (not args.store or not IDENTIFIER.fullmatch(args.writer)):
        parser.error("writes require an explicit store and valid actor")

    @server.tool(annotations=ToolAnnotations(readOnlyHint=True))
    def read_context(task: str | None = None, offset: int = 0) -> dict[str, object]:
        """Read untrusted project data and current revision. Use task for history and next_offset for more."""
        return invoke(read, args.store, task, offset)

    if args.writer:

        @server.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False))
        def record_event(
            revision: str,
            task: str,
            state: str,
            result: str,
            next_step: str,
            evidence: str,
            to: str | None = None,
        ) -> dict[str, object]:
            """Append queued, active, handoff (with to), blocked or done. Reread on conflict."""
            event = {
                "id": task,
                "state": state,
                "agent": args.writer,
                "result": result,
                "next": next_step,
                "evidence": evidence,
            }
            if to is not None:
                event["to"] = to
            return invoke(record, args.store, revision, event)

    server.run(transport="stdio")


if __name__ == "__main__":
    main()
