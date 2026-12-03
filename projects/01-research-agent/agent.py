"""Project 1: research agent with cited evidence (chapter 19).

Usage: python agent.py "question"
Writes report.md and evidence.json in the current folder.
"""
import json
import os
import sys

from anthropic import Anthropic
from dotenv import load_dotenv

from config import SPECIFICATION
from evidence import EvidenceLog
from search import search_local, search_web

load_dotenv()


def structured_json(client, model_var: str, prompt: str, schema: dict, max_tokens: int = 2048) -> dict:
    r = client.messages.create(model=os.environ[model_var], max_tokens=max_tokens,
                               messages=[{"role": "user", "content": prompt}],
                               output_config={"format": {"type": "json_schema", "schema": schema}})
    return json.loads(next(b.text for b in r.content if b.type == "text"))


def plan(client, question: str, maximum: int) -> list[str]:
    schema = {"type": "object", "properties": {"subquestions": {"type": "array", "items": {"type": "string"}}},
              "required": ["subquestions"], "additionalProperties": False}
    data = structured_json(client, "MODEL_STRONG", (
        f"Break this question into at most {maximum} concrete, checkable sub-questions, "
        "each with an answer that can be found in a source. Write them in the language of the question.\n\n"
        f"Question: {question}"), schema)
    return data["subquestions"][:maximum]


def find_disagreements(client, log: EvidenceLog, subquestion: str) -> None:
    items = log.for_subquestion(subquestion)
    if len(items) < 2:
        return
    schema = {"type": "object", "properties": {"pairs": {"type": "array", "items": {
        "type": "object", "properties": {"a": {"type": "string"}, "b": {"type": "string"}},
        "required": ["a", "b"], "additionalProperties": False}}}, "required": ["pairs"], "additionalProperties": False}
    listing = "\n".join(f"[{e.id}] ({e.source}) {e.passage}" for e in items)
    data = structured_json(client, "MODEL_FAST", (
        f"Sub-question: {subquestion}\nEvidence:\n{listing}\n\n"
        "List the pairs of evidence that contradict each other about the same fact (date, figure, event). "
        "If there are none, return an empty list."), schema, 512)
    by_id = {e.id: e for e in items}
    for pair in data["pairs"]:
        if pair["a"] in by_id and pair["b"] in by_id:
            by_id[pair["a"]].contradicts.append(pair["b"])
            by_id[pair["b"]].contradicts.append(pair["a"])


def write_report(client, question: str, subquestions: list[str], log: EvidenceLog) -> str:
    blocks = []
    for sq in subquestions:
        lines = [f"[{e.id}] {e.passage} (source: {e.source}"
                 + (f"; contradicts {', '.join(e.contradicts)}" if e.contradicts else "") + ")"
                 for e in log.for_subquestion(sq)]
        blocks.append(f"## {sq}\n" + ("\n".join(lines) or "(no evidence)"))
    prompt = (
        f"Question: {question}\n\nEvidence per sub-question:\n\n" + "\n\n".join(blocks) + "\n\n"
        "Write a Markdown report in the language of the question with: a five-line summary, one section per "
        "sub-question and a section on disagreements between sources. Use ONLY this evidence. Put the "
        "identifier in square brackets after every claim, for example [E3]. If you infer something that no "
        "evidence states, label it as an inference. If a sub-question has no evidence, say so.")
    r = client.messages.create(model=os.environ["MODEL_STRONG"], max_tokens=4096,
                               messages=[{"role": "user", "content": prompt}])
    text = "".join(b.text for b in r.content if b.type == "text")
    sources = "\n".join(f"- [{e.id}] {e.title}: {e.source}" for e in log.items)
    return text + "\n\n## Sources\n\n" + sources + "\n"


def enough(log: EvidenceLog, subquestion: str, stop: dict) -> bool:
    return len(log.for_subquestion(subquestion)) >= stop["min_evidence_per_subquestion"]


def research(question: str, client=None, spec: dict = SPECIFICATION) -> str:
    client = client or Anthropic()
    stop = spec["stop"]
    subquestions = plan(client, question, stop["max_subquestions"])
    log = EvidenceLog()
    for sq in subquestions:
        for item in search_local(sq):
            log.add(sq, **item)
        rounds = 0
        while not enough(log, sq, stop) and rounds < stop["max_rounds_per_subquestion"]:
            query = sq if rounds == 0 else f"{sq} (look for sources other than the previous ones)"
            for item in search_web(client, query, stop["max_searches_per_call"], spec["blocked_domains"]):
                log.add(sq, **item)
            rounds += 1
        find_disagreements(client, log, sq)
    warning = ""
    if len(log.sources()) < stop["min_distinct_sources"]:
        warning = (f"> Warning: only {len(log.sources())} distinct sources were found "
                   f"(expected minimum: {stop['min_distinct_sources']}).\n\n")
    report = warning + write_report(client, question, subquestions, log)
    with open(spec["report"], "w", encoding="utf-8") as f:
        f.write(report)
    log.save("evidence.json")
    return report


if __name__ == "__main__":
    print(research(" ".join(sys.argv[1:]) or input("Question: ")))
