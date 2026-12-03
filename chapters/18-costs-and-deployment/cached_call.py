"""Call with prompt caching and configured retries (chapter 18).

A long, stable system prompt is cached: the following calls read it from the cache.
"""
import os
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from costs import PRICES, UsageLog

load_dotenv()
client = anthropic.Anthropic(max_retries=4, timeout=60)   # retries with growing waits on 429 and 5xx
usage_log = UsageLog("usage.jsonl", cap_usd=1.0)

MANUAL = Path("manual.md").read_text(encoding="utf-8") if Path("manual.md").exists() else "(put a long manual here)"
SYSTEM = ("You answer questions about this internal manual. Cite the section. "
          "Answer in the language of the question.\n\n" + MANUAL)


def ask(question: str) -> str:
    if usage_log.exceeded():
        raise RuntimeError(f"Spending cap reached: {usage_log.spent:.4f} USD")
    model = os.environ["MODEL_FAST"]
    r = client.messages.create(
        model=model, max_tokens=1024,
        # Breakpoint at the end of the system prompt, the part every question shares
        system=[{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": question}],
    )
    print(f"cache read: {r.usage.cache_read_input_tokens} | written: {r.usage.cache_creation_input_tokens} | uncached: {r.usage.input_tokens}")
    if model in PRICES:  # records the cost if the model is in prices.json
        usage_log.record("manual", model, r.usage)
    else:
        print(f"[{model} is not in prices.json: this call is not in usage.jsonl and does not count toward the cap]")
    return "".join(b.text for b in r.content if b.type == "text")


if __name__ == "__main__":
    for q in ["How do I restart the service?", "Who approves the changes?"]:
        print(ask(q))
