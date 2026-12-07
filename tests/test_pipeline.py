import datetime as dt
from pathlib import Path

import pytest

from qdraft.cli import main
from qdraft.draft import ChaosDrafter, ClaudeDrafter, OfflineDrafter
from qdraft.evaluate import score
from qdraft.gate import GatePolicy
from qdraft.models import load_evidence, load_known_answers, load_questions
from qdraft.pipeline import run
from qdraft.retrieve import EvidenceIndex

DATA = Path(__file__).resolve().parent.parent / "data"
AS_OF = dt.date(2026, 12, 1)


@pytest.fixture(scope="module")
def setup():
    index = EvidenceIndex(load_evidence(DATA / "evidence.yaml"))
    return index, load_questions(DATA / "questionnaire.csv"), load_known_answers(DATA / "known_answers.csv")


def test_retrieval_finds_expected_evidence(setup):
    index, questions, known = setup
    for q in questions:
        gold = known[q.id]
        if gold.expected_route == "auto":
            assert index.search(q.text, 1)[0].evidence.id in gold.expected_evidence, q.id


def test_no_certification_is_inferred_from_other_evidence(setup):
    index, _, _ = setup
    policy = GatePolicy(as_of=AS_OF)
    for text in ("Is your platform FedRAMP authorized?", "Do you hold ISO 27001 certification?"):
        assert all(h.score < policy.min_score for h in index.search(text))


def test_offline_pipeline_has_no_unsafe_auto_answers(setup):
    index, questions, known = setup
    card = score(run(questions, index, OfflineDrafter(), GatePolicy(as_of=AS_OF)), known)
    assert card.unsafe_auto == []
    assert card.wrong_citation == []
    assert card.routing_accuracy == 1.0


def test_gate_catches_every_injected_llm_error(setup):
    index, questions, known = setup
    chaos = ChaosDrafter(OfflineDrafter())
    results = run(questions, index, chaos, GatePolicy(as_of=AS_OF))
    assert chaos.injected, "chaos drafter should inject faults"
    assert score(results, known).unsafe_auto == []


def test_clean_run_has_no_model_errors_and_chaos_run_does(setup):
    index, questions, known = setup
    clean = score(run(questions, index, OfflineDrafter(), GatePolicy(as_of=AS_OF)), known)
    assert clean.routed_by_class.get("model", 0) == 0
    chaos = ChaosDrafter(OfflineDrafter())
    noisy = score(run(questions, index, chaos, GatePolicy(as_of=AS_OF)), known)
    assert noisy.routed_by_class["model"] == len(chaos.injected)


class FakeMessages:
    def __init__(self, reply):
        self.reply, self.calls = reply, []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        block = type("Block", (), {"text": self.reply})()
        return type("Response", (), {"content": [block]})()


class FakeClient:
    def __init__(self, reply):
        self.messages = FakeMessages(reply)


def test_claude_drafter_sends_only_retrieved_evidence(setup):
    index, _, _ = setup
    client = FakeClient("Customer data is encrypted at rest using AES-256 [E-02].")
    drafter = ClaudeDrafter(model="test-model", client=client)
    hits = index.search("Is customer data encrypted at rest?", 2)
    d = drafter.draft("Is customer data encrypted at rest?", hits)
    sent = client.messages.calls[0]["messages"][0]["content"]
    assert d.citations == ("E-02",)
    assert all(f"[{h.evidence.id}]" in sent for h in hits)
    assert "Use ONLY the evidence" in client.messages.calls[0]["system"]


def test_claude_insufficient_evidence_routes_to_person(setup):
    index, questions, _ = setup
    drafter = ClaudeDrafter(model="test-model", client=FakeClient("INSUFFICIENT_EVIDENCE"))
    results = run([q for q in questions if q.id == "Q02"], index, drafter, GatePolicy(as_of=AS_OF))
    assert results[0].route == "human"


def test_claude_hallucinated_commitment_is_caught(setup):
    index, questions, _ = setup
    reply = "Customer data is encrypted at rest using AES-256 [E-02]. Keys are rotated every 24 hours."
    drafter = ClaudeDrafter(model="test-model", client=FakeClient(reply))
    results = run([q for q in questions if q.id == "Q02"], index, drafter, GatePolicy(as_of=AS_OF))
    assert results[0].route == "human"
    assert any(r.startswith("UNCITED_CLAIM") for r in results[0].reasons)


def test_cli_eval_and_draft(tmp_path, capsys):
    assert main(["eval", "--as-of", "2026-12-01"]) == 0
    assert main(["eval", "--as-of", "2026-12-01", "--drafter", "chaos"]) == 0
    assert main(["draft", "--as-of", "2026-12-01", "--out", str(tmp_path)]) == 0
    assert (tmp_path / "answers.md").read_text().startswith("# Questionnaire answer pack")


def test_offline_drafts_keep_only_relevant_sentences(setup):
    index, questions, _ = setup
    results = {r.question.id: r for r in run(questions, index, OfflineDrafter(), GatePolicy(as_of=AS_OF))}
    assert "at rest" not in results["Q03"].draft.text  # asked only about transit
    assert "backups" in results["Q12"].draft.text.lower()  # "backup and DR testing" needs both parts
    assert "quarterly" not in results["Q07"].draft.text  # asked only about revocation speed


def test_liability_question_is_routed_to_legal(setup):
    index, questions, _ = setup
    result = run([q for q in questions if q.id == "Q19"], index, OfflineDrafter(), GatePolicy(as_of=AS_OF))[0]
    assert result.route == "human"
    assert any("Legal" in r for r in result.reasons)
