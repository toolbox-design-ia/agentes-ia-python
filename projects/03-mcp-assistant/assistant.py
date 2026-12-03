"""Project 3: personal assistant that combines several MCP servers of your own (chapter 21).

Usage: python assistant.py
Commands: /prompts lists the servers' prompts; /prompt_name uses one; "exit" quits.
"""
import asyncio
import json
import os
import sqlite3
import sys
from contextlib import AsyncExitStack
from datetime import datetime
from pathlib import Path

from anthropic import AsyncAnthropic
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import get_default_environment, stdio_client

load_dotenv()
BASE = Path(__file__).resolve().parent
SEP = "__"  # full tool name: server__tool
INSTRUCTIONS = ("You are a personal assistant. Use the tools when you need data or actions. "
                "If an action is denied or blocked, do not try to achieve it another way: tell the user. "
                "Answer in the language the user writes in.")


class AuditLog:
    def __init__(self, path: Path):
        self.con = sqlite3.connect(path)
        self.con.execute("""CREATE TABLE IF NOT EXISTS audit (
            date TEXT, tool TEXT, arguments TEXT, decision TEXT, error INTEGER)""")

    def record(self, tool: str, arguments: dict, decision: str, error: bool = False) -> None:
        with self.con:
            self.con.execute("INSERT INTO audit VALUES (?, ?, ?, ?, ?)",
                             (datetime.now().isoformat(timespec="seconds"), tool,
                              json.dumps(arguments, ensure_ascii=False), decision, int(error)))


class Assistant:
    def __init__(self, servers: dict, policies: dict, client=None, confirm=input, db: Path = BASE / "assistant.db"):
        self.config, self.policies, self.confirm = servers, policies, confirm
        self.client = client or AsyncAnthropic()
        self.db = db
        self.audit = AuditLog(db)
        self.sessions: dict[str, ClientSession] = {}
        self.tools: list[dict] = []
        self.prompts: dict[str, tuple[str, str]] = {}  # name -> (server, original name)
        self.context = ""

    async def connect(self, stack: AsyncExitStack) -> None:
        for name, cfg in self.config.items():
            env = get_default_environment() | {"ASSISTANT_DB": str(self.db)} | cfg.get("env", {})
            params = StdioServerParameters(command=sys.executable, args=[str(BASE / cfg["script"])], env=env)
            read, write = await stack.enter_async_context(stdio_client(params))
            session = await stack.enter_async_context(ClientSession(read, write))
            await session.initialize()
            self.sessions[name] = session
            for t in (await session.list_tools()).tools:
                self.tools.append({"name": f"{name}{SEP}{t.name}",
                                   "description": t.description or "", "input_schema": t.input_schema})
            for p in (await session.list_prompts()).prompts:
                self.prompts[p.name] = (name, p.name)
            for r in (await session.list_resources()).resources:
                content = await session.read_resource(str(r.uri))
                text = "\n".join(c.text for c in content.contents if hasattr(c, "text"))
                self.context += f"\n<resource uri=\"{r.uri}\">\n{text}\n</resource>"

    def policy(self, tool: str) -> str:
        return self.policies["tools"].get(tool, self.policies["default"])

    async def run_tool(self, tool: str, arguments: dict) -> tuple[str, bool]:
        policy = self.policy(tool)
        if policy == "block":
            self.audit.record(tool, arguments, "blocked")
            return f"The tool {tool} is blocked by the assistant's policy.", True
        decision = "allowed"
        if policy == "confirm":
            print(f"\n[Confirmation] {tool}\n{json.dumps(arguments, ensure_ascii=False, indent=2)}")
            if self.confirm("Do you authorize this action? (y/n) ").strip().lower() != "y":
                self.audit.record(tool, arguments, "denied")
                return "The user has denied this action.", True
            decision = "approved"
        server, name = tool.split(SEP, 1)
        output = await self.sessions[server].call_tool(name, arguments)
        text = "\n".join(c.text for c in output.content if c.type == "text")
        self.audit.record(tool, arguments, decision, bool(output.is_error))
        return text, bool(output.is_error)

    async def turn(self, messages: list, max_steps: int = 10) -> str:
        system = INSTRUCTIONS + f"\nToday's date: {datetime.now():%Y-%m-%d}." + \
            ("\nInitial context:" + self.context if self.context else "")
        for _ in range(max_steps):
            r = await self.client.messages.create(model=os.environ["MODEL_STRONG"], max_tokens=2048,
                                                  system=system, tools=self.tools, messages=messages)
            messages.append({"role": "assistant", "content": r.content})
            if r.stop_reason != "tool_use":
                return "".join(b.text for b in r.content if b.type == "text")
            results = []
            for b in r.content:
                if b.type == "tool_use":
                    text, error = await self.run_tool(b.name, b.input)
                    results.append({"type": "tool_result", "tool_use_id": b.id, "content": text, "is_error": error})
            messages.append({"role": "user", "content": results})
        return "(step limit reached)"

    async def prompt_text(self, name: str) -> str | None:
        if name not in self.prompts:
            return None
        server, original = self.prompts[name]
        p = await self.sessions[server].get_prompt(original)
        return "\n".join(m.content.text for m in p.messages if m.content.type == "text")


async def main() -> None:
    servers = json.loads((BASE / "servers.json").read_text(encoding="utf-8"))
    policies = json.loads((BASE / "policies.json").read_text(encoding="utf-8"))
    assistant = Assistant(servers, policies)
    async with AsyncExitStack() as stack:
        await assistant.connect(stack)
        print(f"{len(assistant.tools)} tools from {len(assistant.sessions)} servers. Type 'exit' to quit.")
        messages = []
        while (entry := (await asyncio.to_thread(input, "\nYou: ")).strip()).lower() != "exit":
            if entry == "/prompts":
                print(", ".join(f"/{p}" for p in assistant.prompts) or "(none)")
                continue
            if entry.startswith("/"):
                entry = await assistant.prompt_text(entry[1:]) or entry
            messages.append({"role": "user", "content": entry})
            print("\nAssistant:", await assistant.turn(messages))


if __name__ == "__main__":
    asyncio.run(main())
