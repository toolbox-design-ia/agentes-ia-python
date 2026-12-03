"""Reasoning with adjustable effort, self-consistency and self-critique with an exit (chapter 13)."""
import os
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()


def text_of(response) -> str:
    return "".join(b.text for b in response.content if b.type == "text").strip()


def ask(client, prompt: str, effort: str | None = None, max_tokens: int = 2048) -> str:
    """One call. With 'effort' it turns on the model's adaptive thinking."""
    extra = {}
    if effort:
        extra = {"thinking": {"type": "adaptive"}, "output_config": {"effort": effort}}
    response = client.messages.create(
        model=os.environ["MODEL_STRONG"], max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}], **extra,
    )
    return text_of(response)


def self_consistency(client, question: str, options: list[str], n: int = 5) -> tuple[str, Counter]:
    """Asks for n independent answers in parallel and returns the most voted option."""
    prompt = (f"{question}\n\nAnswer only with one of these options, without explanation: "
              + ", ".join(options))
    with ThreadPoolExecutor(max_workers=n) as pool:
        votes = list(pool.map(lambda _: ask(client, prompt, max_tokens=50), range(n)))
    count = Counter(v for v in votes if v in options)
    winner = count.most_common(1)[0][0] if count else "no agreement"
    return winner, count


REVIEW_PROMPT = """Review this answer to the task.

Task: {task}
Criteria it must meet:
{criteria}

Answer:
{answer}

Look for (a) an incorrect or unsupported statement and (b) a criterion that is not met.
If you find neither, reply exactly: COMPLETE
If you find either, write the corrected version, changing only those points."""


def reflect(client, task: str, criteria: list[str], max_cycles: int = 2) -> tuple[str, int]:
    """Generates an answer and reviews it at most max_cycles times. Returns (answer, cycles used)."""
    answer = ask(client, task)
    for cycle in range(1, max_cycles + 1):
        revision = ask(client, REVIEW_PROMPT.format(
            task=task, criteria="\n".join(f"- {c}" for c in criteria), answer=answer))
        if revision.strip() == "COMPLETE":
            return answer, cycle
        answer = revision
    return answer, max_cycles


if __name__ == "__main__":
    client = Anthropic()
    print(ask(client, "What is wrong with this plan: migrate the database on Friday at 18:00 without a prior backup?", effort="high"))
    print(self_consistency(client, "Is this email urgent? 'The production server has not responded since 9:00.'", ["urgent", "normal", "ignore"]))
    print(reflect(client, "Summarize in three sentences what MCP is.", ["Exactly three sentences", "Mentions host, client and server"]))
