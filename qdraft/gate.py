"""The verification gate: decides which drafts a person must answer instead.

The gate is the product. A drafter that is right 95% of the time is only useful
if the other 5% is caught before it reaches a customer as a commitment.
"""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass, field

from .draft import CITATION, SENTENCE_SPLIT
from .models import Draft
from .retrieve import Hit

# Topics that need an owner's sign-off even when evidence exists.
SENSITIVE_TOPICS = {
    "AI or model data use (Product and Privacy sign-off)": re.compile(
        r"\b(ai|artificial intelligence|machine learning|llms?|large language models?|generative)\b", re.I
    ),
    "contract terms (Legal sign-off)": re.compile(
        r"\b(liabilit\w*|indemn\w*|unlimited|penalt\w*|service credits?|warrant\w*)\b", re.I
    ),
    "future commitments (Product sign-off)": re.compile(r"\b(roadmap|plan to|will you build)\b", re.I),
}

ABSOLUTES = re.compile(r"\b(always|never|guarantee[sd]?|100%|fully|completely|no risk)\b", re.I)


@dataclass
class GatePolicy:
    min_score: float = 8.5  # BM25 floor for "evidence supports this"; tuned on data/known_answers.csv
    max_evidence_age_days: int = 365
    as_of: dt.date = field(default_factory=dt.date.today)


def sensitive_reasons(question: str) -> list[str]:
    return [f"SENSITIVE_TOPIC: {label}" for label, pattern in SENSITIVE_TOPICS.items() if pattern.search(question)]


def check(question: str, hits: list[Hit], draft: Draft, policy: GatePolicy) -> list[str]:
    """Return the reasons a person must answer. Empty list means the draft may proceed."""
    reasons: list[str] = []
    supported = {h.evidence.id: h.evidence for h in hits}

    if not hits:
        return ["NO_EVIDENCE: nothing in the approved library supports an answer"] + sensitive_reasons(question)
    if draft.stop_reason == "max_tokens":
        # A cut-off draft says nothing about the evidence; do not let it pass as "insufficient evidence".
        return ["TRUNCATED_DRAFT: the model reached its max_tokens output limit before finishing (thinking counts toward the limit); raise QDRAFT_MAX_TOKENS and re-run"] + sensitive_reasons(question)
    if draft.insufficient or not draft.text.strip():
        return ["NO_EVIDENCE: drafter found the evidence insufficient"] + sensitive_reasons(question)

    reasons.extend(sensitive_reasons(question))

    cited = draft.citations
    unknown = [c for c in cited if c not in supported]
    if unknown:
        reasons.append(f"UNKNOWN_CITATION: cites {', '.join(unknown)}, which was not in the retrieved evidence")

    for sentence in SENTENCE_SPLIT.split(draft.text.strip()):
        if sentence and not CITATION.search(sentence):
            reasons.append(f'UNCITED_CLAIM: "{sentence[:80]}"')

    cited_evidence = [supported[c] for c in cited if c in supported]
    for ev in cited_evidence:
        if ev.sensitive and not any(r.startswith("SENSITIVE_TOPIC") for r in reasons):
            reasons.append(f"SENSITIVE_TOPIC: {ev.id} is marked for owner sign-off ({ev.owner})")
        age = (policy.as_of - ev.last_reviewed).days
        if age > policy.max_evidence_age_days:
            reasons.append(f"STALE_EVIDENCE: {ev.id} last reviewed {ev.last_reviewed} ({age} days ago)")

    evidence_text = " ".join(ev.statement for ev in cited_evidence)
    for word in {m.group(0).lower() for m in ABSOLUTES.finditer(draft.text)}:
        if word not in evidence_text.lower():
            reasons.append(f'OVERCLAIM: "{word}" is not supported by the cited evidence')

    return reasons
