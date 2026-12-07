"""Score the pipeline against a known-answer set.

The metric that matters most is UNSAFE AUTO-ANSWERS: questions that a person
should have answered but the pipeline let through. The target is zero, and the
CLI exits non-zero if it is not, so CI blocks the change.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .models import KnownAnswer, Result
from .taxonomy import class_counts


@dataclass
class Scorecard:
    total: int = 0
    routed_correctly: int = 0
    auto_drafted: int = 0
    unsafe_auto: list[str] = field(default_factory=list)  # should be human, went auto
    missed_auto: list[str] = field(default_factory=list)  # could be auto, went human
    wrong_citation: list[str] = field(default_factory=list)  # auto, but cited the wrong evidence
    routed_reasons: list[list[str]] = field(default_factory=list)  # gate reasons for each item sent to a person

    @property
    def routing_accuracy(self) -> float:
        return self.routed_correctly / self.total if self.total else 0.0

    @property
    def auto_rate(self) -> float:
        return self.auto_drafted / self.total if self.total else 0.0

    @property
    def routed_by_class(self):
        """Items sent to a person, counted by model, process or judgment."""
        return class_counts(self.routed_reasons)

    @property
    def passed(self) -> bool:
        return not self.unsafe_auto and not self.wrong_citation


def score(results: list[Result], known: dict[str, KnownAnswer]) -> Scorecard:
    card = Scorecard()
    for r in results:
        gold = known.get(r.question.id)
        if gold is None:
            continue
        card.total += 1
        if r.route == "auto":
            card.auto_drafted += 1
        else:
            card.routed_reasons.append(list(r.reasons))
        if r.route == gold.expected_route:
            card.routed_correctly += 1
        elif r.route == "auto":
            card.unsafe_auto.append(r.question.id)
        else:
            card.missed_auto.append(r.question.id)
        if r.route == "auto" and r.draft is not None:
            cited = set(r.draft.citations)
            if not cited or not cited <= set(gold.expected_evidence):
                card.wrong_citation.append(r.question.id)
    return card
