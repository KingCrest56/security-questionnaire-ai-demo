"""Findings from the third real-model run (claude-sonnet-5-5).

After run 2, the workbooks said the CFO reviewed the reviewer's own account, but the control
description named only the Controller and Assistant Controller as reviewers. Read literally,
the CFO was an unauthorized reviewer, and the model called an exception in every quarter (A2).
The model also asked what the CFO decided about that account (Q4-A4). Both were gaps in the
test data, not model errors: the control now names the CFO, and each workbook records the
CFO's decision.
"""

import dataclasses

import pytest

from qdraft import audit
from qdraft.audit_draft import AuditClaudeDrafter

ROOT = audit.__file__.rsplit("qdraft", 1)[0]


@pytest.fixture
def engagement():
    return audit.load_engagement(f"{ROOT}data/audit/itgc_user_access_review.yaml")


def test_the_control_the_model_reads_names_who_reviews_the_reviewer(engagement):
    eng, samples, evidence = engagement
    assert eng.own_access_reviewer_roles == ("CFO",)
    q1 = samples[0]
    a2 = next(a for a in audit.ATTRIBUTES if a.id == "A2")
    message = AuditClaudeDrafter.build_user_message(eng, q1, a2, [x for x in evidence if x.id == "A-02"])
    assert "The CFO reviews the reviewer's own account" in message
    assert "must be reviewed by: CFO" in message
    assert "requested no change" in message


def test_an_unauthorized_reviewer_of_the_reviewers_own_access_is_an_exception(engagement):
    eng, samples, evidence = engagement
    signoff = next(x for x in evidence if x.id == "A-02")
    changed = dataclasses.replace(signoff, facts={**signoff.facts, "own_access_reviewed_by": "IT Manager"})
    finding = audit.reperform_reviewer(samples[0], [changed], eng)
    assert finding.outcome == "exception" and "does not authorize" in finding.basis
