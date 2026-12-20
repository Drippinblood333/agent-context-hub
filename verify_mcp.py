import asyncio
import json
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def test():
    params = StdioServerParameters(command=sys.executable,
                                   args=[str(Path(__file__).with_name('server.py'))])
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            assert [t.name for t in (await client.list_tools()).tools] == ['read_context']
            result = await client.call_tool('read_context', {})
            assert not result.isError and 'status' in json.loads(result.content[0].text)
            print("PASS MCP stdio initialize, list, read_context")


asyncio.run(test())
