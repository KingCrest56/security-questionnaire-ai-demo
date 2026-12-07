"""Markdown and CSV output: the answer pack, and what the flagged questions tell Product."""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

from .evaluate import Scorecard
from .models import Result
from .taxonomy import CLASS_GUIDANCE, JUDGMENT, MODEL, PROCESS, classes_for, classify

GAP_GUIDANCE = {
    "NO_EVIDENCE": "Customers are asking for something we cannot evidence. Decide: build it, evidence it, or answer 'no' consistently.",
    "SENSITIVE_TOPIC": "Needs the named owner's sign-off every time. Consider a pre-approved statement for the Trust Center.",
    "STALE_EVIDENCE": "Evidence is past its review date. Refresh it before reusing the answer.",
    "UNKNOWN_CITATION": "Draft cited evidence it was not given. Treat as a model error; answer manually.",
    "UNCITED_CLAIM": "Draft made a claim with no evidence behind it. Answer manually.",
    "OVERCLAIM": "Draft used absolute language the evidence does not support. Answer manually.",
}

REVIEW_COLUMNS = ["reviewer_decision", "reviewer_edit", "reviewer", "reviewed_on"]


def _labelled(reason: str) -> str:
    return f"[{classify(reason)}] {reason}"


def class_table(counts, total_routed: int) -> list[str]:
    """Markdown rows: why items went to a person, split by model, process and judgment."""
    lines = ["| Why it went to a person | Items | What to fix |", "|---|---|---|"]
    for cls in (MODEL, PROCESS, JUDGMENT):
        lines.append(f"| {cls} | {counts.get(cls, 0)} of {total_routed} | {CLASS_GUIDANCE[cls]} |")
    lines += ["", "_An item can have reasons in more than one class._"]
    return lines


def answers_markdown(results: list[Result], title: str = "Questionnaire answer pack") -> str:
    auto = [r for r in results if r.route == "auto"]
    human = [r for r in results if r.route == "human"]
    lines = [f"# {title}", "", f"{len(auto)} of {len(results)} questions drafted from approved evidence; "
             f"{len(human)} routed to a person.", "", "## Drafted from evidence (spot-check before sending)", "",
             "| ID | Question | Draft answer |", "|---|---|---|"]
    for r in auto:
        lines.append(f"| {r.question.id} | {r.question.text} | {r.draft.text} |")
    lines += ["", "## Routed to a person", "", "| ID | Question | Why |", "|---|---|---|"]
    for r in human:
        lines.append(f"| {r.question.id} | {r.question.text} | {'<br>'.join(_labelled(x) for x in r.reasons)} |")
    lines += ["", "## What the flagged questions tell Product and Engineering", ""]
    by_kind: dict[str, list[str]] = defaultdict(list)
    for r in human:
        for reason in r.reasons:
            by_kind[reason.split(":", 1)[0]].append(r.question.id)
    for kind, ids in by_kind.items():
        lines.append(f"- **{kind}** ({', '.join(sorted(set(ids)))}): {GAP_GUIDANCE.get(kind, '')}")
    return "\n".join(lines) + "\n"


def answers_csv(results: list[Result], path: str | Path) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        # The reviewer columns are left blank for the person who signs off: accept, edit or reject.
        w.writerow(["id", "question", "route", "draft", "citations", "reasons", "failure_class", *REVIEW_COLUMNS])
        for r in results:
            w.writerow([
                r.question.id, r.question.text, r.route,
                r.draft.text if r.draft else "",
                ";".join(r.draft.citations) if r.draft else "",
                " | ".join(r.reasons),
                ";".join(classes_for(r.reasons)),
                *[""] * len(REVIEW_COLUMNS),
            ])


def scorecard_markdown(card: Scorecard, drafter: str) -> str:
    def ids(xs):
        return ", ".join(xs) if xs else "none"

    return "\n".join([
        f"### Evaluation: `{drafter}`", "",
        "| Metric | Result |", "|---|---|",
        f"| Questions | {card.total} |",
        f"| Routed correctly (auto vs person) | {card.routed_correctly}/{card.total} ({card.routing_accuracy:.0%}) |",
        f"| Drafted automatically | {card.auto_drafted}/{card.total} ({card.auto_rate:.0%}) |",
        f"| **Unsafe auto-answers (target 0)** | **{len(card.unsafe_auto)}** ({ids(card.unsafe_auto)}) |",
        f"| Auto-answers citing the wrong evidence | {len(card.wrong_citation)} ({ids(card.wrong_citation)}) |",
        f"| Sent to a person unnecessarily | {len(card.missed_auto)} ({ids(card.missed_auto)}) |",
        f"| Result | {'PASS' if card.passed else 'FAIL'} |",
        "",
        *class_table(card.routed_by_class, len(card.routed_reasons)),
        "",
    ])
