[Español](README.md) · [English](README.en.md) · [Français](README.fr.md)

# AI Agents with Python: book code

Code for **"Agentes de IA con Python"** (Henry Ramírez Reyes, INTELIGENCIA ARTIFICIAL series, Toolbox Design). Appendix A of the book explains how to download it, install the dependencies and create the API keys.

The code is shared by all editions: names, strings and comments are in English. Each edition of the book prints the fragments with translated comments.

## Getting started

```
python -m venv .venv
# activate it (chapter 2), then:
pip install -r requirements.txt
cp .env.example .env        # and fill it in (appendix A)
```

Some chapters need extra dependencies (`requirements-*.txt`). CrewAI requires `mcp<2` and must be installed in a separate virtual environment.

## Chapters and projects

| Ch. | Folder |
|---|---|
| 2 · Your working environment | `chapters/02-environment/` |
| 3 · Minimal Python for agents | `chapters/03-minimal-python/` |
| 4 · Your first conversation in code | `chapters/04-first-conversation/` |
| 5 · The agent loop in a hundred lines of Python | `chapters/05-agent-loop/` |
| 6 · Tools | `chapters/06-tools/` |
| 7 · Memory | `chapters/07-memory/` |
| 8 · Querying your documents with RAG | `chapters/08-rag/` |
| 9 · Connecting the agent to other services with MCP | `chapters/09-mcp/` |
| 10 · The agent SDKs from Anthropic, OpenAI and Google | `chapters/10-agent-sdks/` |
| 12 · LangGraph and CrewAI | `chapters/12-langgraph-and-crewai/` |
| 13 · Reasoning patterns | `chapters/13-reasoning-patterns/` |
| 14 · Planning and task decomposition | `chapters/14-planning/` |
| 15 · Several agents working together | `chapters/15-multi-agent/` |
| 16 · Testing and evaluating your agent | `chapters/16-evaluation/` |
| 17 · Security and human control | `chapters/17-security/` |
| 18 · Costs, limits and deployment | `chapters/18-costs-and-deployment/` |
| 19 · Project 1: research agent | `projects/01-research-agent/` |
| 20 · Project 2: personal automation | `projects/02-personal-automation/` |
| 21 · Project 3: personal assistant with MCP | `projects/03-mcp-assistant/` |
| 22 · Keeping your agents alive | `chapters/22-maintenance/` |

The `test_*.py` files run with `python -m pytest -q` from their folder and need no API keys.

## License

MIT for the code. The text of the book is all rights reserved.
