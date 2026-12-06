import datetime as dt

import pytest

from qdraft.draft import Draft, cite_sentences, citations_in
from qdraft.gate import GatePolicy, check
from qdraft.models import Evidence
from qdraft.retrieve import Hit

AS_OF = dt.date(2026, 12, 1)


def ev(id_="E-02", statement="Data is encrypted at rest using AES-256.", reviewed=dt.date(2026, 8, 1), sensitive=False):
    return Evidence(id=id_, title="t", statement=statement, source="s", owner="Owner",
                    last_reviewed=reviewed, sensitive=sensitive)


def draft_of(text):
    return Draft(text=text, drafter="test", citations=citations_in(text))


@pytest.fixture
def policy():
    return GatePolicy(as_of=AS_OF)


def test_clean_cited_draft_passes(policy):
    e = ev()
    assert check("Is data encrypted at rest?", [Hit(e, 10)], draft_of(cite_sentences(e.statement, e.id)), policy) == []


def test_uncited_sentence_is_flagged(policy):
    e = ev()
    reasons = check("q", [Hit(e, 10)], draft_of("Data is encrypted [E-02]. We are also ISO certified."), policy)
    assert any(r.startswith("UNCITED_CLAIM") for r in reasons)


def test_citation_outside_retrieved_evidence_is_flagged(policy):
    reasons = check("q", [Hit(ev(), 10)], draft_of("Data is encrypted [E-99]."), policy)
    assert any(r.startswith("UNKNOWN_CITATION") for r in reasons)


def test_overclaim_not_in_evidence_is_flagged(policy):
    reasons = check("q", [Hit(ev(), 10)], draft_of("Data is always encrypted [E-02]."), policy)
    assert any(r.startswith("OVERCLAIM") for r in reasons)


def test_absolute_word_present_in_evidence_is_allowed(policy):
    e = ev(statement="MFA is enforced for all workforce access.")
    assert check("q", [Hit(e, 10)], draft_of("MFA is enforced for all workforce access [E-02]."), policy) == []


def test_stale_evidence_is_flagged(policy):
    e = ev(reviewed=dt.date(2024, 10, 1))
    reasons = check("q", [Hit(e, 10)], draft_of(cite_sentences(e.statement, e.id)), policy)
    assert any(r.startswith("STALE_EVIDENCE") for r in reasons)


@pytest.mark.parametrize("question", [
    "Do you use customer data to train AI models?",
    "Will you accept unlimited liability?",
    "Is this on your roadmap?",
])
def test_sensitive_topics_need_owner_sign_off(policy, question):
    e = ev()
    reasons = check(question, [Hit(e, 10)], draft_of(cite_sentences(e.statement, e.id)), policy)
    assert any(r.startswith("SENSITIVE_TOPIC") for r in reasons)


def test_security_awareness_training_is_not_mistaken_for_ai(policy):
    e = ev()
    reasons = check("Do employees complete security awareness training?", [Hit(e, 10)],
                    draft_of(cite_sentences(e.statement, e.id)), policy)
    assert reasons == []


def test_evidence_marked_sensitive_needs_sign_off(policy):
    e = ev(sensitive=True)
    reasons = check("neutral question", [Hit(e, 10)], draft_of(cite_sentences(e.statement, e.id)), policy)
    assert any(r.startswith("SENSITIVE_TOPIC") for r in reasons)


def test_insufficient_draft_routes_to_person(policy):
    reasons = check("q", [Hit(ev(), 10)], Draft(text="", drafter="test", insufficient=True), policy)
    assert reasons and reasons[0].startswith("NO_EVIDENCE")
