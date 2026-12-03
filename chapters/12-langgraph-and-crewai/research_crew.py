"""A research team with CrewAI: a researcher and a writer working in sequence (chapter 12).

The search tool is simulated, like the nodes of research_graph.py: replace it with a real one.
Needs its own virtual environment with requirements-crewai.txt (CrewAI requires mcp<2).
Usage: python research_crew.py
"""
import os

from crewai import LLM, Agent, Crew, Process, Task
from crewai.tools import tool
from dotenv import load_dotenv

load_dotenv()
llm = LLM(model=f"anthropic/{os.environ['MODEL_STRONG']}", max_tokens=4096)


@tool("search_sources")
def search_tool(query: str) -> str:
    """Searches for sources about a topic and returns title, link and summary of each."""
    return "\n".join(
        f"- Source {i} about {query}: https://example.com/{i} (simulated summary {i})" for i in range(1, 6)
    )


researcher = Agent(
    role="Technical source researcher",
    goal="Find verifiable sources about the question",
    backstory="You work for a technical publisher and only use primary sources.",
    tools=[search_tool],
    llm=llm,
)
writer = Agent(
    role="Technical writer",
    goal="Write a short, accurate answer from the sources you receive",
    backstory="You write for readers who are learning. You only state what the sources support.",
    llm=llm,
)
task = Task(
    description="Gather five sources about {question} with their link.",
    expected_output="A list of five sources with title, link and a one-line summary.",
    agent=researcher,
)
writing_task = Task(
    description="Answer {question} in one paragraph, citing the links of the sources. "
                "Write in the language of the question.",
    expected_output="One paragraph with the links it relies on.",
    agent=writer,
)
crew = Crew(agents=[researcher, writer], tasks=[task, writing_task], process=Process.sequential)

if __name__ == "__main__":
    result = crew.kickoff(inputs={"question": "What is MCP?"})
    print(result.raw)
