import datetime as dt
import json
from pathlib import Path

from qdraft import runlog
from qdraft.cli import main
from qdraft.draft import ChaosDrafter, ClaudeDrafter, OfflineDrafter


def test_cli_draft_writes_a_reproducible_run_record(tmp_path):
    assert main(["draft", "--as-of", "2026-12-01", "--out", str(tmp_path)]) == 0
    record = json.loads((tmp_path / "run-record.json").read_text())
    assert record["schema"] == runlog.SCHEMA
    assert record["policy"] == {"min_score": 8.5, "max_evidence_age_days": 365, "as_of": "2026-12-01"}
    assert set(record["inputs"]) == {"evidence", "questionnaire"}
    assert all(len(v["sha"]) == 12 for v in record["inputs"].values())
    assert record["summary"]["items"] == len(record["items"]) == 22
    routed = [i for i in record["items"] if i["route"] == "human"]
    assert routed and all(i["reasons"] and i["failure_class"] for i in routed)


def test_prompt_changes_change_the_fingerprint():
    a = runlog.drafter_info(ClaudeDrafter(model="m", client=object()))
    b = runlog.drafter_info(ClaudeDrafter(model="m", company="OtherCo", client=object()))
    assert a["model"] == "m" and a["prompt_sha"] != b["prompt_sha"]


def test_wrapped_drafter_is_recorded():
    info = runlog.drafter_info(ChaosDrafter(OfflineDrafter()))
    assert info["wraps"]["name"] == "offline-extractive"


def test_reviewer_columns_are_left_for_the_person_who_signs_off(tmp_path):
    main(["draft", "--as-of", "2026-12-01", "--out", str(tmp_path)])
    header = (tmp_path / "answers.csv").read_text().splitlines()[0]
    assert header.endswith("failure_class,reviewer_decision,reviewer_edit,reviewer,reviewed_on,reviewer_minutes")


def test_generated_at_can_be_fixed_for_repeatable_output(tmp_path):
    p = tmp_path / "e.txt"
    p.write_text("x")
    rec = runlog.run_record(scenario="s", drafter=OfflineDrafter(), policy={}, inputs={"e": p}, summary={},
                            items=[], generated_at=dt.datetime(2026, 12, 7, tzinfo=dt.timezone.utc))
    assert rec["generated_at"] == "2026-12-07T00:00:00+00:00"
    assert rec["inputs"]["e"]["path"] == Path(p).name
