"""The published sample outputs must be exactly what the current code produces.

If a change alters the output, run scripts/regenerate-samples.sh and commit the result,
so the run records always name the version that produced them.
"""

import json
import re
from pathlib import Path

import qdraft
from qdraft.cli import main

SAMPLES = Path(__file__).resolve().parent.parent / "docs" / "sample-output"


def _record(path: Path) -> dict:
    record = json.loads(path.read_text(encoding="utf-8"))
    record.pop("generated_at")
    return record


def test_published_run_records_name_the_current_version():
    for path in (SAMPLES / "run-record.json", SAMPLES / "audit" / "run-record.json"):
        assert json.loads(path.read_text())["qdraft_version"] == qdraft.__version__, path


def test_published_audit_sample_reproduces_exactly(tmp_path):
    published = (SAMPLES / "audit" / "workpaper.md").read_text(encoding="utf-8")
    prepared_on = re.search(r"\| Prepared by \| .+ \| (\d{4}-\d{2}-\d{2}) \|", published).group(1)
    assert main(["audit", "--out", str(tmp_path), "--preparer", "Frank Akah", "--prepared-on", prepared_on]) == 0
    assert (tmp_path / "workpaper.md").read_text(encoding="utf-8") == published
    assert _record(tmp_path / "run-record.json") == _record(SAMPLES / "audit" / "run-record.json")
    assert (tmp_path / "reviewer-log.csv").read_text() == (SAMPLES / "audit" / "reviewer-log.csv").read_text()


def test_published_questionnaire_sample_reproduces_exactly(tmp_path):
    assert main(["draft", "--as-of", "2026-12-01", "--out", str(tmp_path)]) == 0
    for name in ("answers.md", "answers.csv"):
        assert (tmp_path / name).read_text(encoding="utf-8") == (SAMPLES / name).read_text(encoding="utf-8"), name
    assert _record(tmp_path / "run-record.json") == _record(SAMPLES / "run-record.json")
