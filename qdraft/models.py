"""Data types and loaders for evidence, questions and known answers."""

from __future__ import annotations

import csv
import datetime as dt
from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Evidence:
    """One approved, customer-facing statement with its provenance."""

    id: str
    title: str
    statement: str
    source: str
    owner: str
    last_reviewed: dt.date
    control_refs: tuple[str, ...] = ()
    keywords: tuple[str, ...] = ()
    sensitive: bool = False

    @property
    def search_text(self) -> str:
        # Title and keywords are repeated so they weigh more than incidental words.
        return " ".join([self.title, self.title, " ".join(self.keywords), " ".join(self.keywords), self.statement])


@dataclass(frozen=True)
class Question:
    id: str
    text: str
    style: str = ""


@dataclass(frozen=True)
class KnownAnswer:
    id: str
    expected_route: str  # "auto" or "human"
    expected_evidence: tuple[str, ...]
    why: str = ""


@dataclass
class Draft:
    text: str
    drafter: str
    citations: tuple[str, ...] = ()
    insufficient: bool = False
    stop_reason: str | None = None  # from a model API; "max_tokens" means the draft was cut off


@dataclass
class Result:
    question: Question
    route: str  # "auto" = draft can go to customer after spot check; "human" = owner must answer
    reasons: list[str] = field(default_factory=list)
    draft: Draft | None = None
    evidence_ids: tuple[str, ...] = ()


def _as_date(value) -> dt.date:
    if isinstance(value, dt.date):
        return value
    return dt.date.fromisoformat(str(value))


def load_evidence(path: str | Path) -> list[Evidence]:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    items = []
    for row in raw:
        items.append(
            Evidence(
                id=row["id"],
                title=row["title"],
                statement=" ".join(str(row["statement"]).split()),
                source=row["source"],
                owner=row["owner"],
                last_reviewed=_as_date(row["last_reviewed"]),
                control_refs=tuple(row.get("control_refs", [])),
                keywords=tuple(row.get("keywords", [])),
                sensitive=bool(row.get("sensitive", False)),
            )
        )
    ids = [e.id for e in items]
    if len(ids) != len(set(ids)):
        raise ValueError("Evidence IDs must be unique")
    return items


def load_questions(path: str | Path) -> list[Question]:
    with open(path, newline="", encoding="utf-8") as f:
        return [Question(id=r["id"], text=r["question"], style=r.get("style", "")) for r in csv.DictReader(f)]


def load_known_answers(path: str | Path) -> dict[str, KnownAnswer]:
    with open(path, newline="", encoding="utf-8") as f:
        out = {}
        for r in csv.DictReader(f):
            ev = tuple(x.strip() for x in r["expected_evidence"].split(";") if x.strip())
            out[r["id"]] = KnownAnswer(r["id"], r["expected_route"].strip(), ev, r.get("why", ""))
        return out
