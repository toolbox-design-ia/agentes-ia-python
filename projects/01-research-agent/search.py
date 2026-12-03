"""Web search with Claude's hosted tool and optional local search (chapter 19)."""
import os
import sys
from pathlib import Path

WEB_TOOL = {"type": "web_search_20250305", "name": "web_search"}


def search_web(client, subquestion: str, max_searches: int = 3, blocked=()) -> list[dict]:
    """Searches the web and returns the passages Claude cites, with their URL and title.

    Web search citations come inside the text blocks of the response:
    each one carries url, title and cited_text (the literal text from the source)."""
    tool = dict(WEB_TOOL, max_uses=max_searches)
    if blocked:
        tool["blocked_domains"] = list(blocked)
    messages = [{"role": "user", "content": (
        f"Find reliable information to answer: {subquestion}\n"
        "Prefer primary sources (official documentation, papers, public bodies). "
        "Summarize what you find in a few sentences, citing the sources.")}]
    for _ in range(5):  # the API may pause a long turn with stop_reason="pause_turn"
        response = client.messages.create(model=os.environ["MODEL_FAST"], max_tokens=2048,
                                          tools=[tool], messages=messages)
        if response.stop_reason != "pause_turn":
            break
        messages = messages + [{"role": "assistant", "content": response.content}]
    citations = []
    for block in response.content:
        for c in (getattr(block, "citations", None) or []):
            if c.type == "web_search_result_location":
                citations.append({"source": c.url, "title": c.title or c.url, "passage": c.cited_text, "kind": "web"})
    return citations


def search_local(subquestion: str, n: int = 3) -> list[dict]:
    """Uses the chapter 8 index if it exists in this folder; otherwise returns nothing."""
    if not Path("vector_index").exists():
        return []
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "chapters" / "08-rag"))
    from retrieval import search_documents  # noqa: E402  (chapter 8 module)
    results = []
    for block in search_documents(subquestion, n).split("\n\n---\n\n"):
        header, _, text = block.partition("\n")
        if header.startswith("[Source: "):
            source = header[len("[Source: "):].split(" |")[0]
            results.append({"source": source, "title": source, "passage": text[:600], "kind": "local"})
    return results
