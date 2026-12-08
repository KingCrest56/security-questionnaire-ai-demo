import dataclasses
import datetime as dt
import json
import re
import sys
import types
from pathlib import Path

import pytest

from qdraft import audit
from qdraft.audit_draft import (EXPECTED_CHECK, AuditChaosDrafter, AuditClaudeDrafter, AuditDraft,
                                AuditOfflineDrafter, citations_in)
from qdraft.cli import main

DATA = Path(__file__).resolve().parent.parent / "data" / "audit"


@pytest.fixture(scope="module")
def engagement():
    return audit.load_engagement(DATA / "itgc_user_access_review.yaml")


@pytest.fixture(scope="module")
def known():
    return audit.load_known_results(DATA / "known_results.csv")


def _codes(result):
    return {r.split(":", 1)[0] for r in result.reasons}


def test_engagement_loads(engagement):
    eng, samples, evidence = engagement
    assert eng.control_id == "ITGC-AC-03"
    assert [s.id for s in samples] == ["Q1", "Q2", "Q3", "Q4"]
    assert len(evidence) == 12


def test_reperformance_matches_the_expected_result_for_every_item(engagement, known):
    eng, samples, evidence = engagement
    for s in samples:
        ev = [x for x in evidence if x.sample == s.id]
        for attr in audit.ATTRIBUTES:
            assert attr.reperform(s, ev, eng).outcome == known[f"{s.id}-{attr.id}"], f"{s.id}-{attr.id}"


def test_offline_run_misses_no_exceptions(engagement, known):
    card = audit.score(audit.run(*engagement, AuditOfflineDrafter()), known)
    assert card.missed_exceptions == [] and card.unsupported_conclusions == []
    assert card.correct == card.total == 16
    assert len(card.exceptions_flagged) == card.exceptions_total == 2
    assert card.false_alarms == []


def test_every_injected_audit_error_is_caught_by_its_check(engagement, known):
    chaos = AuditChaosDrafter(AuditOfflineDrafter())
    results = {r.item: r for r in audit.run(*engagement, chaos)}
    assert sorted(i for i, f in chaos.injected.items() if f == "false_clear") == ["Q2-A1", "Q3-A4"]
    assert set(chaos.injected.values()) == set(EXPECTED_CHECK)
    for item, fault in chaos.injected.items():
        assert EXPECTED_CHECK[fault] in _codes(results[item]), item
    assert audit.score(list(results.values()), known).missed_exceptions == []


def _sample(engagement, sid):
    eng, samples, evidence = engagement
    s = next(x for x in samples if x.id == sid)
    return eng, s, [x for x in evidence if x.sample == sid]


def test_false_clear_is_a_conclusion_conflict(engagement):
    eng, s, ev = _sample(engagement, "Q2")
    attr = audit.ATTRIBUTES[0]
    finding = attr.reperform(s, ev, eng)
    draft = AuditDraft("The review was signed off [A-05]. Conclusion: No exception noted [A-05].", "test", ("A-05",))
    reasons = audit.check(attr, finding, draft, {"A-05"})
    assert any(r.startswith("CONCLUSION_CONFLICT") for r in reasons)
    assert any(r.startswith("EXCEPTION_FOUND") for r in reasons)


def test_draft_must_state_a_conclusion(engagement):
    eng, s, ev = _sample(engagement, "Q1")
    attr = audit.ATTRIBUTES[0]
    reasons = audit.check(attr, attr.reperform(s, ev, eng), AuditDraft("Signed off on time [A-02].", "t", ("A-02",)),
                          {"A-02"})
    assert any(r.startswith("NO_CONCLUSION") for r in reasons)


@pytest.mark.parametrize("sentence", ["This is not a significant deficiency", "The exception is immaterial",
                                      "This does not rise to a material weakness"])
def test_severity_calls_are_left_to_the_auditor(engagement, sentence):
    eng, s, ev = _sample(engagement, "Q1")
    attr = audit.ATTRIBUTES[0]
    text = f"Signed off on time [A-02]. {sentence} [A-02]. Conclusion: No exception noted [A-02]."
    reasons = audit.check(attr, attr.reperform(s, ev, eng), AuditDraft(text, "t", citations_in(text)), {"A-02"})
    assert any(r.startswith("JUDGMENT_OVERREACH") for r in reasons)


def test_citing_another_samples_evidence_is_flagged(engagement):
    eng, s, ev = _sample(engagement, "Q1")
    attr = audit.ATTRIBUTES[0]
    text = "Signed off on time [A-05]. Conclusion: No exception noted [A-05]."
    reasons = audit.check(attr, attr.reperform(s, ev, eng), AuditDraft(text, "t", citations_in(text)), {"A-02"})
    assert any(r.startswith("UNKNOWN_CITATION") for r in reasons)


def test_listing_produced_after_the_review_cannot_support_completeness(engagement):
    eng, s, ev = _sample(engagement, "Q1")
    moved = [dataclasses.replace(x, date=dt.date(2025, 11, 30)) if x.type == "user_listing" else x for x in ev]
    assert audit.reperform_population(s, moved, eng).outcome == "insufficient"


@pytest.mark.parametrize("facts, expected", [
    ({"reviewer_role": "IT Administrator", "self_review": False}, "exception"),
    ({"reviewer_role": "Controller", "self_review": True}, "exception"),
    ({"reviewer_role": "Controller", "self_review": False}, "pass"),
])
def test_reviewer_rules(engagement, facts, expected):
    eng, s, ev = _sample(engagement, "Q1")
    changed = [dataclasses.replace(x, facts={**x.facts, **facts}) if x.type == "review_signoff" else x for x in ev]
    assert audit.reperform_reviewer(s, changed, eng).outcome == expected


def test_conclusion_on_the_control_always_goes_to_the_auditor(engagement):
    results = audit.run(*engagement, AuditOfflineDrafter())
    text = audit.control_conclusion(engagement[0], results)
    assert text.startswith("JUDGMENT_CALL") and "Q2-A1" in text and "Q4-A3" in text


class _FakeClient:
    def __init__(self, reply):
        self.calls = []
        outer = self

        class Messages:
            def create(self, **kwargs):
                outer.calls.append(kwargs)
                block = type("Block", (), {"text": reply})()
                return type("Response", (), {"content": [block]})()

        self.messages = Messages()


def test_claude_audit_drafter_sees_only_this_samples_evidence_and_a_cleared_exception_is_caught(engagement):
    eng, samples, evidence = engagement
    q2 = [s for s in samples if s.id == "Q2"]
    reply = "The Controller signed off on 2026-01-29 [A-05]. Conclusion: No exception noted [A-05]."
    client = _FakeClient(reply)
    results = {r.item: r for r in audit.run(eng, q2, evidence, AuditClaudeDrafter(model="test-model", client=client))}
    first = client.calls[0]
    assert "Do not judge severity" in first["system"]
    assert "[A-05]" in first["messages"][0]["content"] and "[A-02]" not in first["messages"][0]["content"]
    assert results["Q2-A1"].route == "auditor"
    assert "CONCLUSION_CONFLICT" in _codes(results["Q2-A1"])


def test_cli_audit_writes_workpaper_and_run_record(tmp_path):
    assert main(["audit", "--out", str(tmp_path)]) == 0
    assert main(["audit", "--drafter", "chaos"]) == 0
    workpaper = (tmp_path / "workpaper.md").read_text()
    assert workpaper.startswith("# Draft workpaper: ITGC-AC-03")
    for section in ("## Objective", "## Procedures", "## Results", "## Conclusion on the control", "## Sign-off"):
        assert section in workpaper
    assert "| Reviewed by | | |" in workpaper
    record = json.loads((tmp_path / "run-record.json").read_text())
    assert record["scenario"] == "itgc-user-access-review"
    assert record["summary"]["missed_exceptions"] == []
    assert len(record["items"]) == 16


def test_sign_off_names_the_preparer_with_an_unambiguous_date(tmp_path):
    assert main(["audit", "--out", str(tmp_path), "--preparer", "Frank Akah", "--prepared-on", "2026-12-07"]) == 0
    workpaper = (tmp_path / "workpaper.md").read_text()
    assert "| Prepared by | Frank Akah (drafted with qdraft, audit-offline) | 2026-12-07 |" in workpaper
    assert "| Reviewed by | | |" in workpaper


def test_prepared_on_must_be_an_iso_date():
    with pytest.raises(SystemExit):
        main(["audit", "--prepared-on", "07/12/2026"])


def test_cli_real_model_run_works_end_to_end_without_calling_the_api(tmp_path, monkeypatch):
    """The path the 'Real model run' workflow takes, with the Anthropic client replaced by a stub."""
    calls = []

    class StubAnthropic:
        def __init__(self, *args, **kwargs):
            outer = self

            class Messages:
                def create(self, **kwargs):
                    calls.append(kwargs)
                    first = re.search(r"\[(A-\d+)\]", kwargs["messages"][0]["content"]).group(1)
                    reply = f"The evidence for this test is in [{first}]. Conclusion: No exception noted [{first}]."
                    return type("R", (), {"content": [type("B", (), {"text": reply})()]})()

            self.messages = Messages()

    # Stand in for the SDK module itself, so this runs in CI without the [llm] extra or a key.
    monkeypatch.setitem(sys.modules, "anthropic", types.SimpleNamespace(Anthropic=StubAnthropic))
    monkeypatch.setenv("QDRAFT_MODEL", "claude-test-model")
    code = main(["audit", "--drafter", "claude", "--out", str(tmp_path), "--preparer", "Frank Akah",
                 "--prepared-on", "2026-12-09"])
    record = json.loads((tmp_path / "run-record.json").read_text())
    assert len(calls) == 16 and all(c["model"] == "claude-test-model" for c in calls)
    assert record["drafter"]["model"] == "claude-test-model" and record["drafter"]["prompt_sha"] != "none (deterministic drafter)"
    # A model that clears everything still cannot clear an exception or the evidence gap.
    assert code == 0 and record["summary"]["missed_exceptions"] == []
    routed = {i["id"] for i in record["items"] if i["route"] == "auditor"}
    assert {"Q2-A1", "Q3-A4", "Q4-A3"} <= routed
    assert (tmp_path / "reviewer-log.csv").exists()
    assert "| Prepared by | Frank Akah (drafted with qdraft, claude:claude-test-model) | 2026-12-09 |" in \
        (tmp_path / "workpaper.md").read_text()
