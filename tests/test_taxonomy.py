import re
from pathlib import Path

import pytest

from qdraft.taxonomy import JUDGMENT, MODEL, PROCESS, REASON_CLASS, class_counts, classes_for, classify

SRC = Path(__file__).resolve().parent.parent / "qdraft"


def test_every_reason_the_code_can_emit_has_a_class():
    # Any "CODE:" string literal in the package must be classified, so a new check cannot ship unlabelled.
    emitted = set()
    for path in SRC.rglob("*.py"):
        emitted |= set(re.findall(r'["\']([A-Z][A-Z_]{4,}):', path.read_text(encoding="utf-8")))
    assert emitted, "expected to find gate reason codes"
    assert emitted <= set(REASON_CLASS), sorted(emitted - set(REASON_CLASS))


@pytest.mark.parametrize("reason, expected", [
    ('UNCITED_CLAIM: "We are ISO certified."', MODEL),
    ("UNKNOWN_CITATION: cites E-99", MODEL),
    ("STALE_EVIDENCE: E-09 last reviewed 2024-10-01", PROCESS),
    ("NO_EVIDENCE: nothing in the approved library supports an answer", PROCESS),
    ("SENSITIVE_TOPIC: contract terms (Legal sign-off)", JUDGMENT),
])
def test_classify(reason, expected):
    assert classify(reason) == expected


def test_unknown_reason_fails_loudly():
    with pytest.raises(KeyError):
        classify("NEW_CHECK: something")


def test_items_count_once_per_class():
    reasons = [["NO_EVIDENCE: x", "SENSITIVE_TOPIC: y"], ["UNCITED_CLAIM: z", "OVERCLAIM: w"]]
    assert classes_for(reasons[0]) == [PROCESS, JUDGMENT]
    assert class_counts(reasons) == {PROCESS: 1, JUDGMENT: 1, MODEL: 1}
