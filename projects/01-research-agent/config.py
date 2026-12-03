"""Contract of the research agent (chapter 19)."""
SPECIFICATION = {
    "goal": "Answer a research question with every claim linked to its source.",
    "scope": ["the open web through Claude's web search", "local documents indexed in chapter 8, if any"],
    "output": "report.md with a summary, findings per sub-question, disagreements between sources and a source list; evidence.json",
    "constraints": [
        "every claim carries the identifier of the evidence that supports it",
        "inferences are labeled as such",
        "disagreements between sources are flagged, never silently resolved",
    ],
    "stop": {
        "max_subquestions": 5,
        "min_evidence_per_subquestion": 2,
        "min_distinct_sources": 4,
        "max_rounds_per_subquestion": 2,
        "max_searches_per_call": 3,
    },
    "blocked_domains": [],       # e.g. ["pinterest.com"]
    "report": "report.md",
}
