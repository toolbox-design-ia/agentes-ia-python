"""Agent with the Claude Agent SDK: Claude Code tools plus one of our own (chapter 10).

Usage: python claude_agent_sdk_demo.py
Needs ANTHROPIC_API_KEY in .env.
"""
import asyncio
import os
from typing import Any

from claude_agent_sdk import ClaudeAgentOptions, create_sdk_mcp_server, query, tool
from dotenv import load_dotenv

load_dotenv()


@tool("count_words", "Counts the words in a text.", {"text": str})
async def count_words(args: dict[str, Any]) -> dict[str, Any]:
    n = len(args["text"].split())
    return {"content": [{"type": "text", "text": f"{n} words"}]}


utilities = create_sdk_mcp_server(name="utilities", version="1.0.0", tools=[count_words])

options = ClaudeAgentOptions(
    model=os.environ["MODEL_STRONG"],
    system_prompt="You are an assistant that reviews the texts in this folder. You do not modify files.",
    cwd=".",
    mcp_servers={"utilities": utilities},
    allowed_tools=["Read", "Glob", "mcp__utilities__count_words"],
    disallowed_tools=["Write", "Edit", "Bash"],
    max_turns=10,
)


async def main() -> None:
    async for message in query(prompt="How many words does README.md have?", options=options):
        print(message)


if __name__ == "__main__":
    asyncio.run(main())
