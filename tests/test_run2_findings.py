"""Two findings from the second real-model run (claude-sonnet-5-5).

1. The model put citations just after the full stop ("...deadline. [A-02]"). That cites the
   sentence before it; the checker read it as uncited. A tool limitation, now fixed.
2. The model would not conclude on population completeness because the evidence said the
   Controller reviewed every account yet did not review their own: so who did? The answer key
   had missed that question. The reviewer test now requires evidence of who reviewed the
   reviewer's own access.
"""

import dataclasses
import datetime as dt

import pytest

from qdraft import audit
from qdraft.audit_draft import AuditDraft
from qdraft.draft import claim_sentences
from qdraft.gate import GatePolicy, check
from qdraft.models import Draft, Evidence
from qdraft.retrieve import Hit

ROOT = audit.__file__.rsplit("qdraft", 1)[0]


@pytest.fixture
def engagement():
    return audit.load_engagement(f"{ROOT}data/audit/itgc_user_access_review.yaml")


def test_a_citation_after_the_full_stop_cites_the_sentence_before_it():
    text = "Signed off before the deadline. [A-02] Reviewed 42 accounts. [A-01][A-02] Conclusion: No exception noted [A-02]."
    assert claim_sentences(text) == ["Signed off before the deadline [A-02].", "Reviewed 42 accounts [A-01][A-02].",
                                     "Conclusion: No exception noted [A-02]."]


def test_a_sentence_with_no_citation_anywhere_is_still_caught():
    assert "No citation here." in claim_sentences("No citation here. Cited [A-02].")


def test_audit_check_accepts_citations_after_the_full_stop(engagement):
    eng, samples, evidence = engagement
    q1 = next(s for s in samples if s.id == "Q1")
    attr = next(a for a in audit.ATTRIBUTES if a.id == "A1")
    given = [x for x in evidence if x.sample == "Q1" and x.type in attr.needs]
    finding = attr.reperform(q1, given, eng)
    text = "The Controller signed off on 2025-10-09, before the deadline. [A-02] Conclusion: No exception noted [A-02]."
    draft = AuditDraft(text=text, drafter="t", citations=("A-02",))
    assert audit.check(attr, finding, draft, {"A-02"}) == []


def test_questionnaire_gate_accepts_citations_after_the_full_stop():
    ev = Evidence(id="E-01", title="SOC 2", statement="AcmeHR has a SOC 2 Type II report.", source="SOC 2 report",
                  owner="GRC", last_reviewed=dt.date(2026, 6, 1))
    draft = Draft(text="AcmeHR has a SOC 2 Type II report. [E-01]", drafter="t", citations=("E-01",))
    assert check("Do you have a SOC 2 report?", [Hit(ev, 12.0)], draft, GatePolicy(as_of=dt.date(2026, 12, 1))) == []


def _q1_reviewer(engagement, **facts):
    eng, samples, evidence = engagement
    q1 = next(s for s in samples if s.id == "Q1")
    signoff = next(x for x in evidence if x.id == "A-02")
    changed = dataclasses.replace(signoff, facts={**signoff.facts, **facts})
    if facts.get("own_access_reviewed_by") is None:
        changed.facts.pop("own_access_reviewed_by", None)
    return audit.reperform_reviewer(q1, [changed], eng)


def test_reviewer_test_passes_only_when_someone_else_reviewed_the_reviewers_own_access(engagement):
    assert _q1_reviewer(engagement, own_access_reviewed_by="CFO").outcome == "pass"
    gap = _q1_reviewer(engagement, own_access_reviewed_by=None)
    assert gap.outcome == "insufficient" and "own access" in gap.basis
    assert _q1_reviewer(engagement, own_access_reviewed_by="Controller").outcome == "exception"
