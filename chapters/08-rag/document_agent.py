"""Agent that answers with the sources from your documents (chapter 8).

Run index_documents.py first. Usage: python document_agent.py "your question"
"""
import os
import sys

from anthropic import Anthropic
from dotenv import load_dotenv

from retrieval import SEARCH_TOOL, search_documents

load_dotenv()

SYSTEM = """You are an assistant that answers from the user's documents,
which you access with the search_documents tool.
- Search before answering any question that may be covered by the documents.
- Cite the file and page of every piece of information you use.
- If the documents do not contain the answer, say so. Do not fill in with your own
  knowledge without saying that it does not come from the documents.
- If two documents say different things, point out the difference.
- Answer in the language of the question."""


def answer(question: str, client=None, max_steps: int = 6) -> str:
    client = client or Anthropic()
    messages = [{"role": "user", "content": question}]
    for _ in range(max_steps):
        response = client.messages.create(model=os.environ["MODEL_STRONG"], max_tokens=2048,
                                          system=SYSTEM, tools=[SEARCH_TOOL], messages=messages)
        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")
        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in response.content:
            if block.type == "tool_use":
                try:
                    output = search_documents(**block.input)
                except Exception as e:
                    output = f"[Error] {type(e).__name__}: {e}"
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
        messages.append({"role": "user", "content": results})
    return "[Step limit reached]"


if __name__ == "__main__":
    print(answer(" ".join(sys.argv[1:]) or "What are my documents about?"))
