"""Reviewer log: what a person did with each item after the gate.

The gate makes a weak model safe, not fast. Whether a drafting tool saves time
depends on what reviewers do with its output, so the run record carries the
reviewer's decisions next to the gate's:

- accept: signed off as drafted
- edit:   signed off after changing the wording or the conclusion
- reject: redone by the reviewer

`qdraft audit --out` writes a blank reviewer-log.csv next to the run record, and
`qdraft draft --out` leaves the same columns blank in answers.csv. A reviewer fills
them in, and `qdraft review` checks the log and adds it to the run record.

Nothing here estimates reviewer time. Every number comes from the log.
"""

from __future__ import annotations

import copy
import csv
import datetime as dt
from dataclasses import dataclass
from pathlib import Path

from .report import REVIEW_COLUMNS

DECISIONS = ("accept", "edit", "reject")
DRAFTED_ROUTES = {"auto", "draft"}  # questionnaire and audit names for "passed the gate"
LOG_COLUMNS = ["id", "route", "reasons", "draft", *REVIEW_COLUMNS]


class ReviewLogError(ValueError):
    """The reviewer log cannot be relied on. Every problem found is listed."""


@dataclass(frozen=True)
class ReviewEntry:
    id: str
    decision: str
    edit: str
    reviewer: str
    reviewed_on: dt.date
    minutes: float


def write_template(record: dict, path: str | Path) -> Path:
    """A blank log with one row per item, in the order the run produced them."""
    path = Path(path)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(LOG_COLUMNS)
        for item in record["items"]:
            codes = "; ".join(dict.fromkeys(r.split(":", 1)[0] for r in item.get("reasons", [])))
            w.writerow([item["id"], item["route"], codes, item.get("draft", ""), *[""] * len(REVIEW_COLUMNS)])
    return path


def load_log(path: str | Path, record: dict) -> list[ReviewEntry]:
    """Read the rows a reviewer has completed. Blank rows are items not reviewed yet."""
    known = {item["id"] for item in record["items"]}
    entries: list[ReviewEntry] = []
    problems: list[str] = []
    seen: set[str] = set()
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in ("id", *REVIEW_COLUMNS) if c not in (reader.fieldnames or [])]
        if missing:
            raise ReviewLogError(f"{path}: missing column(s) {', '.join(missing)}")
        for line, row in enumerate(reader, start=2):
            item = (row.get("id") or "").strip()
            decision = (row.get("reviewer_decision") or "").strip().lower()
            if not decision:
                continue
            where = f"row {line} ({item or 'no id'})"
            if item not in known:
                problems.append(f"{where}: id is not in this run")
            if item in seen:
                problems.append(f"{where}: reviewed twice")
            seen.add(item)
            if decision not in DECISIONS:
                problems.append(f"{where}: decision '{decision}' must be one of {', '.join(DECISIONS)}")
            edit = (row.get("reviewer_edit") or "").strip()
            if decision in ("edit", "reject") and not edit:
                problems.append(f"{where}: say what changed, or why it was rejected, in reviewer_edit")
            reviewer = (row.get("reviewer") or "").strip()
            if not reviewer:
                problems.append(f"{where}: name the reviewer")
            try:
                reviewed_on = dt.date.fromisoformat((row.get("reviewed_on") or "").strip())
            except ValueError:
                problems.append(f"{where}: reviewed_on must be a date in YYYY-MM-DD form")
                reviewed_on = None
            try:
                minutes = float((row.get("reviewer_minutes") or "").strip())
                if minutes < 0:
                    raise ValueError
            except ValueError:
                problems.append(f"{where}: reviewer_minutes must be a number of minutes, 0 or more")
                minutes = None
            if reviewed_on is not None and minutes is not None:
                entries.append(ReviewEntry(item, decision, edit, reviewer, reviewed_on, minutes))
    if problems:
        raise ReviewLogError("The reviewer log cannot be relied on:\n  - " + "\n  - ".join(problems))
    return entries


def summarize(record: dict, entries: list[ReviewEntry]) -> dict:
    """Reviewer workload and quality, from the log only."""
    route = {item["id"]: item["route"] for item in record["items"]}
    drafted = {i for i, r in route.items() if r in DRAFTED_ROUTES}

    def bucket(ids: set[str]) -> dict:
        rows = [e for e in entries if e.id in ids]
        return {
            "items": len(ids),
            "reviewed": len(rows),
            **{d: sum(e.decision == d for e in rows) for d in DECISIONS},
            "minutes": round(sum(e.minutes for e in rows), 1),
        }

    open_items = sorted(set(route) - {e.id for e in entries})
    run_day = dt.datetime.fromisoformat(record["generated_at"]).date()
    last = max((e.reviewed_on for e in entries), default=None)
    return {
        "items": len(route),
        "reviewed": len(entries),
        "open": open_items,
        "drafted": bucket(drafted),
        "routed": bucket(set(route) - drafted),
        "reviewer_minutes": round(sum(e.minutes for e in entries), 1),
        # A drafted item the reviewer had to change got past the gate: each one is a candidate test case.
        "drafted_changed_by_reviewer": sorted(e.id for e in entries if e.id in drafted and e.decision != "accept"),
        "signed_off_on": last.isoformat() if last and not open_items else None,
        "days_to_sign_off": (last - run_day).days if last and not open_items else None,
    }


def apply(record: dict, entries: list[ReviewEntry]) -> dict:
    """A copy of the run record with each item's review and the summary added."""
    out = copy.deepcopy(record)
    by_id = {e.id: e for e in entries}
    for item in out["items"]:
        e = by_id.get(item["id"])
        item["review"] = None if e is None else {
            "decision": e.decision, "edit": e.edit, "reviewer": e.reviewer,
            "reviewed_on": e.reviewed_on.isoformat(), "minutes": e.minutes,
        }
    out["review_summary"] = summarize(record, entries)
    return out


def summary_markdown(summary: dict) -> str:
    d, r = summary["drafted"], summary["routed"]
    lines = [
        f"### Reviewer log: {summary['reviewed']} of {summary['items']} items reviewed",
        "",
        "| | Passed the gate | Sent to a person |",
        "|---|---|---|",
        f"| Reviewed | {d['reviewed']} of {d['items']} | {r['reviewed']} of {r['items']} |",
        f"| Accepted as drafted | {d['accept']} | {r['accept']} |",
        f"| Edited | {d['edit']} | {r['edit']} |",
        f"| Rejected and redone | {d['reject']} | {r['reject']} |",
        f"| Reviewer minutes | {d['minutes']:g} | {r['minutes']:g} |",
        "",
    ]
    changed = summary["drafted_changed_by_reviewer"]
    lines.append(
        f"**Drafts the reviewer had to change after they passed the gate:** {', '.join(changed)}. "
        "Each one is a candidate test case: work out which check should have stopped it."
        if changed else "**Drafts the reviewer had to change after they passed the gate:** none.")
    if summary["signed_off_on"]:
        lines.append(f"**Signed off:** {summary['signed_off_on']}, {summary['days_to_sign_off']} day(s) after the run, "
                     f"{summary['reviewer_minutes']:g} reviewer minutes in total.")
    else:
        lines.append(f"**Not signed off yet:** {len(summary['open'])} item(s) still open.")
    return "\n".join(lines) + "\n"
