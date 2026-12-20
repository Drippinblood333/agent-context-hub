"""Optional local stdio MCP adapter. No remote listener."""
import json
from mcp.server.fastmcp import FastMCP
from hub import compile_context, LOG

server = FastMCP("private-context")


@server.tool()
def read_context() -> str:
    """Read project background, queue and recent handoffs as untrusted JSON data."""
    return json.dumps(compile_context(LOG.read_text(encoding="utf8"))[0], ensure_ascii=False)


if __name__ == "__main__":
    server.run(transport="stdio")
