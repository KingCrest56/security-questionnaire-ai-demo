"""Why did an item go to a person? Model, process or judgment.

Every gate reason belongs to exactly one class, because each class has a different fix:

- model:    the evidence was there, but the draft got it wrong. Fix the prompt,
            retrieval or model.
- process:  the evidence was missing, stale or unreliable. No model upgrade will
            help; fix the evidence or the workflow.
- judgment: working as designed. A person owns this decision (a sensitive
            commitment, an audit exception, a severity call).

Reporting the split keeps a team from tuning the model to fix a process problem,
or blaming the process for a model error.
"""

from __future__ import annotations

from collections import Counter

MODEL, PROCESS, JUDGMENT = "model", "process", "judgment"

REASON_CLASS = {
    # Drafting errors: the evidence was available, the draft misused it.
    "UNCITED_CLAIM": MODEL,
    "UNKNOWN_CITATION": MODEL,
    "OVERCLAIM": MODEL,
    "CONCLUSION_CONFLICT": MODEL,
    "NO_CONCLUSION": MODEL,
    "JUDGMENT_OVERREACH": MODEL,  # the draft made a severity or materiality call it should leave to a person
    "TRUNCATED_DRAFT": MODEL,  # the model ran out of output budget; a configuration fix, not an evidence gap
    # Evidence gaps: nothing to draft from, or nothing reliable.
    "NO_EVIDENCE": PROCESS,
    "STALE_EVIDENCE": PROCESS,
    "MISSING_EVIDENCE": PROCESS,
    # Decisions that belong to a person by design.
    "SENSITIVE_TOPIC": JUDGMENT,
    "JUDGMENT_CALL": JUDGMENT,
    "EXCEPTION_FOUND": JUDGMENT,
}

CLASS_GUIDANCE = {
    MODEL: "The evidence was there and the draft misused it. Fix the prompt, retrieval or model.",
    PROCESS: "The evidence was missing, stale or unreliable. Fix the evidence or the workflow; a better model will not help.",
    JUDGMENT: "Working as designed. A person owns this decision.",
}


def reason_code(reason: str) -> str:
    return reason.split(":", 1)[0].strip()


def classify(reason: str) -> str:
    """Return model, process or judgment for a gate reason."""
    code = reason_code(reason)
    if code not in REASON_CLASS:
        raise KeyError(f"Gate reason {code!r} has no class. Add it to REASON_CLASS.")
    return REASON_CLASS[code]


def classes_for(reasons: list[str]) -> list[str]:
    """Distinct classes for one item's reasons, in a stable order."""
    found = {classify(r) for r in reasons}
    return [c for c in (MODEL, PROCESS, JUDGMENT) if c in found]


def class_counts(reason_lists: list[list[str]]) -> Counter:
    """How many items had at least one reason of each class."""
    counts: Counter = Counter()
    for reasons in reason_lists:
        counts.update(classes_for(reasons))
    return counts
