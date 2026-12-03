"""Claude agent that uses the tools of an MCP server (chapter 9).

Usage: python mcp_agent.py "Save a note about today's meeting"
"""
import asyncio
import os
import sys

from anthropic import Anthropic
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
SERVER = StdioServerParameters(command=sys.executable, args=["notes_server.py"])


async def answer(request: str, client=None, max_steps: int = 8) -> str:
    client = client or Anthropic()
    async with stdio_client(SERVER) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            # Translate each MCP tool into the Anthropic API format
            tools = [
                {"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
                for t in (await session.list_tools()).tools
            ]
            messages = [{"role": "user", "content": request}]

            for _ in range(max_steps):
                response = client.messages.create(
                    model=os.environ["MODEL_STRONG"], max_tokens=2048,
                    tools=tools, messages=messages,
                )
                if response.stop_reason != "tool_use":
                    return "".join(b.text for b in response.content if b.type == "text")
                messages.append({"role": "assistant", "content": response.content})
                results = []
                for block in response.content:
                    if block.type != "tool_use":
                        continue
                    output = await session.call_tool(block.name, block.input)
                    text = "\n".join(c.text for c in output.content if c.type == "text")
                    results.append({"type": "tool_result", "tool_use_id": block.id,
                                    "content": text, "is_error": bool(output.is_error)})
                messages.append({"role": "user", "content": results})
    return "[Step limit reached]"


if __name__ == "__main__":
    print(asyncio.run(answer(" ".join(sys.argv[1:]) or "Which notes do I have?")))
