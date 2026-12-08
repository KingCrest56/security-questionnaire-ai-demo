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
    "TRUNCATED_DRAFT": "The model ran out of output budget before finishing. Raise QDRAFT_MAX_TOKENS and re-run.",
    "OVERCLAIM": "Draft used absolute language the evidence does not support. Answer manually.",
}

REVIEW_COLUMNS = ["reviewer_decision", "reviewer_edit", "reviewer", "reviewed_on", "reviewer_minutes"]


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
        # The reviewer columns are left blank for the person who signs off: accept, edit or reject,
        # with the minutes it took. `qdraft review` reads them back.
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


# ---------------------------------------------------------------------------
# Audit scenario


def audit_workpaper_markdown(engagement, results, conclusion: str, preparer: str = "", prepared_on: str = "") -> str:
    """A draft workpaper: objective, procedures, results, the conclusion left to the auditor, and sign-off."""
    from .audit import attribute_tests

    drafted = [r for r in results if r.route == "draft"]
    routed = [r for r in results if r.route == "auditor"]
    samples = sorted({r.sample.id for r in results})
    drafter = results[0].draft.drafter if results else ""
    lines = [
        f"# Draft workpaper: {engagement.control_id} user access review",
        "",
        "> Synthetic demo data for a fictional company. Prepared by an AI drafter and checked by the qdraft gate; "
        "nothing here is final until a reviewer signs off.",
        "",
        f"**Client:** {engagement.client}  ",
        f"**Application:** {engagement.application}  ",
        f"**Period:** {engagement.period_start} to {engagement.period_end}  ",
        f"**Control:** {engagement.control}",
        "",
        "## Objective",
        "",
        f"Determine whether {engagement.control_id} operated effectively throughout the period.",
        "",
        "## Procedures",
        "",
        f"- **Population and samples.** The control operates quarterly. All {len(samples)} quarterly reviews in the "
        f"period were tested ({', '.join(samples)}).",
        "- **Attributes.** Each review was tested against the four attributes below, using the client's evidence. "
        "Days are calendar days.",
        "- **Information produced by the entity (IPE).** The user listing is relied on only if it is system-generated, "
        "with report parameters, and produced between quarter end and the review.",
        "- **Re-performance.** The gate re-performed every attribute from the evidence and compared its result with "
        "the drafted conclusion before anything was placed in this workpaper.",
        "",
        "| Attribute | Test |",
        "|---|---|",
    ]
    for aid, name, test in attribute_tests(engagement):
        lines.append(f"| {aid}: {name} | {test} |")
    lines += [
        "",
        "## Results",
        "",
        f"{len(drafted)} of {len(results)} test results drafted for reviewer sign-off; {len(routed)} routed to the auditor.",
        "",
        "### Drafted for reviewer sign-off",
        "",
        "| Item | Test | Draft result |",
        "|---|---|---|",
    ]
    for r in drafted:
        lines.append(f"| {r.item} | {r.attribute.name} | {r.draft.text} |")
    lines += ["", "### Routed to the auditor", "", "| Item | Test | Why | Draft, for context |", "|---|---|---|---|"]
    for r in routed:
        lines.append(f"| {r.item} | {r.attribute.name} | {'<br>'.join(_labelled(x) for x in r.reasons)} | {r.draft.text} |")
    lines += [
        "",
        "## Conclusion on the control",
        "",
        f"- {_labelled(conclusion)}",
        "",
        "## Sign-off",
        "",
        "| Role | Name | Date |",
        "|---|---|---|",
        f"| Prepared by | {preparer + ' (drafted with qdraft, ' + drafter + ')' if preparer else 'qdraft (' + drafter + ')'} "
        f"| {prepared_on} |",
        "| Reviewed by | | |",
        "",
    ]
    return "\n".join(lines)


def audit_scorecard_markdown(card, drafter: str) -> str:
    def ids(xs):
        return ", ".join(xs) if xs else "none"

    return "\n".join([
        f"### Audit evaluation: `{drafter}`", "",
        "| Metric | Result |", "|---|---|",
        f"| Test results (4 quarterly samples x 4 attributes) | {card.total} |",
        f"| Correct outcome (clear, exception or evidence gap) | {card.correct}/{card.total} |",
        f"| Drafted for reviewer sign-off | {card.drafted}/{card.total} |",
        f"| **Missed exceptions (target 0)** | **{len(card.missed_exceptions)}** ({ids(card.missed_exceptions)}) |",
        f"| **Conclusions without reliable evidence (target 0)** | **{len(card.unsupported_conclusions)}** "
        f"({ids(card.unsupported_conclusions)}) |",
        f"| Exceptions flagged to the auditor | {len(card.exceptions_flagged)}/{card.exceptions_total} |",
        f"| Sent to the auditor unnecessarily | {len(card.false_alarms)} ({ids(card.false_alarms)}) |",
        f"| Result | {'PASS' if card.passed else 'FAIL'} |",
        "",
        *class_table(card.routed_by_class, len(card.routed_reasons)),
        "",
    ])
