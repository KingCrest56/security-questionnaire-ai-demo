"""The reviewer log: decisions and minutes come only from what the reviewer records.

The logs written here are synthetic test fixtures, not measured reviewer times.
"""

import csv
import json

import pytest

from qdraft import review
from qdraft.cli import main


@pytest.fixture
def audit_run(tmp_path):
    assert main(["audit", "--out", str(tmp_path)]) == 0
    return tmp_path


def _fill(path, decisions: dict[str, tuple]):
    """decisions: id -> (decision, edit, minutes, reviewed_on)."""
    rows = list(csv.DictReader(open(path, newline="", encoding="utf-8")))
    for row in rows:
        if row["id"] in decisions:
            d, edit, minutes, on = decisions[row["id"]]
            row.update(reviewer_decision=d, reviewer_edit=edit, reviewer="Test Reviewer",
                       reviewed_on=on, reviewer_minutes=str(minutes))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def test_audit_run_writes_a_blank_log_with_one_row_per_item(audit_run):
    rows = list(csv.DictReader(open(audit_run / "reviewer-log.csv", newline="", encoding="utf-8")))
    assert [r["id"] for r in rows][:2] == ["Q1-A1", "Q1-A2"] and len(rows) == 16
    assert all(not r["reviewer_decision"] and not r["reviewer_minutes"] for r in rows)
    q4 = next(r for r in rows if r["id"] == "Q4-A3")
    assert q4["route"] == "auditor" and q4["reasons"] == "MISSING_EVIDENCE"


def test_nothing_reviewed_means_nothing_signed_off(audit_run):
    record = json.loads((audit_run / "run-record.json").read_text())
    summary = review.summarize(record, review.load_log(audit_run / "reviewer-log.csv", record))
    assert summary["reviewed"] == 0 and summary["reviewer_minutes"] == 0
    assert summary["signed_off_on"] is None and len(summary["open"]) == 16


def test_review_reports_workload_and_drafts_that_got_past_the_gate(audit_run):
    log = audit_run / "reviewer-log.csv"
    record = json.loads((audit_run / "run-record.json").read_text())
    every = {i["id"]: ("accept", "", 1, "2026-12-09") for i in record["items"]}
    every["Q1-A1"] = ("edit", "Added the review date to the first sentence", 4, "2026-12-09")
    every["Q4-A3"] = ("reject", "Requested GL_USER_ACCESS with parameters; retested", 20, "2026-12-10")
    _fill(log, every)
    out = audit_run / "reviewed.json"
    assert main(["review", "--run", str(audit_run / "run-record.json"), "--log", str(log), "--out", str(out)]) == 0
    reviewed = json.loads(out.read_text())
    s = reviewed["review_summary"]
    assert s["reviewed"] == 16 and s["open"] == []
    assert s["drafted"]["edit"] == 1 and s["routed"]["reject"] == 1
    assert s["drafted_changed_by_reviewer"] == ["Q1-A1"]
    assert s["reviewer_minutes"] == 14 + 4 + 20
    assert s["signed_off_on"] == "2026-12-10"
    q1 = next(i for i in reviewed["items"] if i["id"] == "Q1-A1")
    assert q1["review"]["decision"] == "edit" and q1["review"]["minutes"] == 4
    # The original run record is left as it was when --out is given.
    assert "review_summary" not in json.loads((audit_run / "run-record.json").read_text())


@pytest.mark.parametrize("row, message", [
    (("approve", "", 2, "2026-12-09"), "must be one of accept, edit, reject"),
    (("edit", "", 2, "2026-12-09"), "say what changed"),
    (("accept", "", -1, "2026-12-09"), "reviewer_minutes must be a number"),
    (("accept", "", 2, "09/12/2026"), "YYYY-MM-DD"),
])
def test_a_log_that_cannot_be_relied_on_is_refused(audit_run, row, message, capsys):
    log = audit_run / "reviewer-log.csv"
    _fill(log, {"Q1-A1": row})
    assert main(["review", "--run", str(audit_run / "run-record.json"), "--log", str(log)]) == 2
    assert message in capsys.readouterr().err


def test_unknown_items_are_refused(audit_run):
    record = json.loads((audit_run / "run-record.json").read_text())
    record["items"] = record["items"][:1]  # pretend the run only had Q1-A1
    log = audit_run / "reviewer-log.csv"
    _fill(log, {"Q1-A2": ("accept", "", 1, "2026-12-09")})
    with pytest.raises(review.ReviewLogError, match="not in this run"):
        review.load_log(log, record)


def test_questionnaire_answers_csv_works_as_a_reviewer_log(tmp_path):
    assert main(["draft", "--as-of", "2026-12-01", "--out", str(tmp_path)]) == 0
    _fill(tmp_path / "answers.csv", {"Q01": ("accept", "", 1.5, "2026-12-02")})
    assert main(["review", "--run", str(tmp_path / "run-record.json"), "--log", str(tmp_path / "answers.csv")]) == 0
    s = json.loads((tmp_path / "run-record.json").read_text())["review_summary"]
    assert s["reviewed"] == 1 and s["drafted"]["accept"] == 1 and s["reviewer_minutes"] == 1.5
