"""The search-validate-draft loop as a LangGraph graph, with checkpoints and human approval (chapter 12).

The nodes are simulated functions so the example runs without an API: replace them
with calls to the model and your tools.
Usage: python research_graph.py
"""
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

MAX_ROUNDS = 3


class State(TypedDict, total=False):
    question: str
    sources: list[str]
    rounds: int
    draft: str
    approved: bool


def search(state: State) -> dict:
    round_ = state.get("rounds", 0) + 1
    new = [f"source {round_}.{i}" for i in range(1, 3)]  # the real search would go here
    return {"sources": state.get("sources", []) + new, "rounds": round_}


def validate(state: State) -> str:
    """Conditional edge: decides the next node from the state."""
    if len(state["sources"]) >= 4:
        return "draft"
    if state["rounds"] >= MAX_ROUNDS:
        return "escalate"
    return "search"


def draft(state: State) -> dict:
    return {"draft": f"Answer to '{state['question']}' based on {len(state['sources'])} sources."}


def review(state: State) -> dict:
    # interrupt() stops the graph and keeps the state until someone answers.
    decision = interrupt({"draft": state["draft"], "question": "Do you approve the draft? (y/n)"})
    return {"approved": decision == "y"}


def escalate(state: State) -> dict:
    return {"draft": "Not enough sources were found; asking a person for help."}


graph = StateGraph(State)
graph.add_node("search", search)
graph.add_node("draft", draft)
graph.add_node("review", review)
graph.add_node("escalate", escalate)
graph.add_edge(START, "search")
graph.add_conditional_edges("search", validate, ["search", "draft", "escalate"])
graph.add_edge("draft", "review")
graph.add_edge("review", END)
graph.add_edge("escalate", END)

app = graph.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "research-1"}}
    result = app.invoke({"question": "What is MCP?"}, config)
    print("Paused for review:", result["__interrupt__"][0].value)
    final = app.invoke(Command(resume=input("Do you approve the draft? (y/n) ").strip()), config)
    print(final)
