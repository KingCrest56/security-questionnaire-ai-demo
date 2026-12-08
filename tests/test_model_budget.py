"""Current Claude models think before answering, and thinking counts toward max_tokens.

The first real-model run used a 400-token limit: most drafts came back empty or cut off.
The gate still let nothing unsafe through, but a cut-off draft must be labelled as a
model-side configuration problem, never as missing evidence.
"""

import datetime as dt
import types

import pytest

from qdraft import audit
from qdraft.audit_draft import AuditClaudeDrafter
from qdraft.draft import DEFAULT_MAX_TOKENS, ClaudeDrafter, response_text
from qdraft.gate import GatePolicy, check
from qdraft.models import Evidence
from qdraft.retrieve import Hit
from qdraft.runlog import drafter_info
from qdraft.taxonomy import classes_for


def _client(text, stop="end_turn", thinking=True):
    calls = []

    class Messages:
        def create(self, **kwargs):
            calls.append(kwargs)
            blocks = [types.SimpleNamespace(type="thinking", thinking="")] if thinking else []
            blocks.append(types.SimpleNamespace(type="text", text=text))
            return types.SimpleNamespace(content=blocks, stop_reason=stop)

    return types.SimpleNamespace(messages=Messages(), calls=calls)


def test_default_budget_leaves_room_for_thinking(monkeypatch):
    monkeypatch.delenv("QDRAFT_MAX_TOKENS", raising=False)
    assert DEFAULT_MAX_TOKENS >= 4096
    assert AuditClaudeDrafter(model="m", client=object()).max_tokens == DEFAULT_MAX_TOKENS
    monkeypatch.setenv("QDRAFT_MAX_TOKENS", "8000")
    assert ClaudeDrafter(model="m", client=object()).max_tokens == 8000
    assert drafter_info(AuditClaudeDrafter(model="m", client=object()))["max_tokens"] == 8000


def test_thinking_blocks_are_not_part_of_the_draft():
    response = types.SimpleNamespace(content=[types.SimpleNamespace(type="thinking", thinking="private"),
                                              types.SimpleNamespace(type="text", text="Answer [A-01].")])
    assert response_text(response) == "Answer [A-01]."


@pytest.fixture
def engagement():
    root = audit.__file__.rsplit("qdraft", 1)[0]
    return audit.load_engagement(f"{root}data/audit/itgc_user_access_review.yaml")


def test_a_cut_off_audit_draft_is_flagged_as_a_model_problem(engagement):
    eng, samples, evidence = engagement
    q1 = [s for s in samples if s.id == "Q1"]
    client = _client("The Controller signed off the Q1 review on 2025-10-09 after rev", stop="max_tokens")
    results = audit.run(eng, q1, evidence, AuditClaudeDrafter(model="m", client=client))
    first = results[0]
    assert client.calls[0]["max_tokens"] == DEFAULT_MAX_TOKENS
    assert first.route == "auditor" and first.draft.stop_reason == "max_tokens"
    assert any(r.startswith("TRUNCATED_DRAFT") for r in first.reasons)
    assert classes_for(first.reasons) == ["model"]


def test_a_cut_off_questionnaire_draft_is_not_reported_as_missing_evidence():
    ev = Evidence(id="E-01", title="SOC 2", statement="AcmeHR has a SOC 2 Type II report.", source="SOC 2 report",
                  owner="GRC", last_reviewed=dt.date(2026, 6, 1))
    hit = Hit(evidence=ev, score=12.0)
    drafter = ClaudeDrafter(model="m", client=_client("", stop="max_tokens"))
    draft = drafter.draft("Do you have a SOC 2 report?", [hit])
    reasons = check("Do you have a SOC 2 report?", [hit], draft, GatePolicy(as_of=dt.date(2026, 12, 1)))
    assert reasons[0].startswith("TRUNCATED_DRAFT")
    assert not any(r.startswith("NO_EVIDENCE") for r in reasons)
