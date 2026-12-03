"""Two agents with separate contexts: a researcher and a reviewer (chapter 15).

The researcher extracts claims from some documents, quoting the literal passage.
The reviewer checks each claim separately and in parallel, seeing only the
claim and the quoted document, never the researcher's reasoning.
Usage: python researcher_reviewer.py folder_with_txt "question"
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

CLAIMS_SCHEMA = {
    "type": "object",
    "properties": {"claims": {"type": "array", "items": {
        "type": "object",
        "properties": {"text": {"type": "string"}, "file": {"type": "string"}, "quote": {"type": "string"}},
        "required": ["text", "file", "quote"], "additionalProperties": False}}},
    "required": ["claims"], "additionalProperties": False,
}
VERDICT_SCHEMA = {
    "type": "object",
    "properties": {"verdict": {"type": "string", "enum": ["supported", "partial", "not_supported"]},
                   "reason": {"type": "string"}},
    "required": ["verdict", "reason"], "additionalProperties": False,
}

RESEARCHER_SYSTEM = """You answer questions from the documents you receive.
Return short claims. Each one names the file and copies literally
the passage that supports it. Do not claim anything that is not in the documents.
Write the claims in the language of the question."""

REVIEWER_SYSTEM = """You check whether a claim is supported by a document.
Assume the claim may be wrong. It is 'supported' only if the document
says the same; 'partial' if it says something similar but narrower; 'not_supported' if it
does not say it or says something else. Explain the reason in one sentence,
in the language of the claim."""


def call(client, system, content, schema, model):
    response = client.messages.create(
        model=os.environ[model], max_tokens=2048, system=system,
        messages=[{"role": "user", "content": content}],
        output_config={"format": {"type": "json_schema", "schema": schema}},
    )
    return json.loads(next(b.text for b in response.content if b.type == "text"))


def research(client, question: str, documents: dict[str, str]) -> list[dict]:
    corpus = "\n\n".join(f"<document file='{n}'>\n{t}\n</document>" for n, t in documents.items())
    data = call(client, RESEARCHER_SYSTEM, f"{corpus}\n\nQuestion: {question}",
                CLAIMS_SCHEMA, "MODEL_STRONG")
    return data["claims"]


def review(client, claim: dict, documents: dict[str, str]) -> dict:
    # Minimal context: the claim and the document it quotes. Nothing else.
    document = documents.get(claim["file"])
    if document is None:
        return {**claim, "verdict": "not_supported", "reason": "it quotes a file that does not exist"}
    if claim["quote"] not in document:  # cheap check, no model needed
        return {**claim, "verdict": "not_supported", "reason": "the quote does not appear literally in the document"}
    content = f"Claim: {claim['text']}\n\nDocument {claim['file']}:\n{document}"
    return {**claim, **call(client, REVIEWER_SYSTEM, content, VERDICT_SCHEMA, "MODEL_FAST")}


def in_parallel(function, items, max_threads: int = 5) -> list:
    """Runs function(item) at the same time for independent items and keeps the order."""
    with ThreadPoolExecutor(max_workers=max_threads) as pool:
        return list(pool.map(function, items))


def research_and_review(client, question: str, documents: dict[str, str]) -> list[dict]:
    claims = research(client, question, documents)
    return in_parallel(lambda c: review(client, c, documents), claims)


if __name__ == "__main__":
    folder, question = Path(sys.argv[1]), " ".join(sys.argv[2:])
    docs = {p.name: p.read_text(encoding="utf-8") for p in sorted(folder.glob("*.txt"))}
    for r in research_and_review(Anthropic(), question, docs):
        print(f"[{r['verdict']}] {r['text']} ({r['file']}) - {r['reason']}")
