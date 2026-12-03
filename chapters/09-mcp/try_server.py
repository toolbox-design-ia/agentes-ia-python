"""Connects to notes_server.py, lists its capabilities and calls a tool (chapter 9)."""
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PARAMETERS = StdioServerParameters(command=sys.executable, args=["notes_server.py"])


async def main() -> None:
    async with stdio_client(PARAMETERS) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            for t in tools.tools:
                print(f"- {t.name}: {t.description}")
            result = await session.call_tool("create_note", {"title": "MCP test", "text": "First note."})
            print(result.content[0].text)
            resource = await session.read_resource("notes://index")
            print(resource.contents[0].text)


asyncio.run(main())
