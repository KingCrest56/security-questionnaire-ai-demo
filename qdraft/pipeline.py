"""Retrieve -> draft -> verify, for one question or a whole questionnaire."""

from __future__ import annotations

from .draft import Drafter
from .gate import GatePolicy, check, sensitive_reasons
from .models import Question, Result
from .retrieve import EvidenceIndex


def answer(question: Question, index: EvidenceIndex, drafter: Drafter, policy: GatePolicy) -> Result:
    hits = [h for h in index.search(question.text, k=3) if h.score >= policy.min_score]
    if not hits:
        reasons = ["NO_EVIDENCE: nothing in the approved library supports an answer"] + sensitive_reasons(question.text)
        return Result(question, "human", reasons)
    draft = drafter.draft(question.text, hits)
    reasons = check(question.text, hits, draft, policy)
    return Result(
        question=question,
        route="human" if reasons else "auto",
        reasons=reasons,
        draft=draft,
        evidence_ids=tuple(h.evidence.id for h in hits),
    )


def run(questions: list[Question], index: EvidenceIndex, drafter: Drafter, policy: GatePolicy) -> list[Result]:
    return [answer(q, index, drafter, policy) for q in questions]
