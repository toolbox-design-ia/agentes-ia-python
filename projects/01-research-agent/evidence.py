"""Evidence log: each passage with its source and identifier (chapter 19)."""
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class Evidence:
    id: str
    subquestion: str
    source: str          # URL or "file.pdf, p. 12"
    title: str
    passage: str         # literal quoted text
    kind: str            # "web" or "local"
    contradicts: list[str] = field(default_factory=list)


class EvidenceLog:
    def __init__(self):
        self.items: list[Evidence] = []

    def add(self, subquestion: str, source: str, title: str, passage: str, kind: str) -> Evidence | None:
        """Adds a new piece of evidence; ignores the same passage from the same source."""
        if any(e.source == source and e.passage == passage for e in self.items):
            return None
        ev = Evidence(f"E{len(self.items) + 1}", subquestion, source, title, passage, kind)
        self.items.append(ev)
        return ev

    def for_subquestion(self, subquestion: str) -> list[Evidence]:
        return [e for e in self.items if e.subquestion == subquestion]

    def sources(self) -> set[str]:
        return {e.source for e in self.items}

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps([asdict(e) for e in self.items], ensure_ascii=False, indent=2),
                              encoding="utf-8")
