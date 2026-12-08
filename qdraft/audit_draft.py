"""Drafters for audit test results.

- AuditOfflineDrafter: deterministic stand-in, so the demo runs without an API key.
  It cites the evidence it was given and states a conclusion with its basis.
- AuditClaudeDrafter: asks Claude to write the test result from the evidence only.
- AuditChaosDrafter: injects the mistakes that matter in audit, above all a
  "No exception noted" where the evidence shows an exception, to prove the gate
  catches each one with the check designed for it.
"""

from __future__ import annotations

import os

from .audit import CITATION, PHRASE_FOR, Attribute, AuditDraft, AuditEvidence, Engagement, Sample
from .draft import cite_sentences, default_max_tokens, response_text

AUDIT_SYSTEM_PROMPT = """You draft one test result for an audit workpaper.
Rules:
- Use ONLY the evidence passages provided. Do not use outside knowledge.
- End every sentence with the ID of the passage that supports it, in square brackets, e.g. [A-02].
- State the facts the test needs: dates, counts, who performed the review, what was removed and when.
- Finish with exactly one of: "Conclusion: No exception noted [ID].", "Conclusion: Exception noted [ID].",
  or "Conclusion: Unable to conclude [ID]." Use "Unable to conclude" if the evidence cannot be relied on.
- Do not judge severity, materiality or whether a deficiency exists. That is the auditor's call.
- At most four sentences."""


def citations_in(text: str) -> tuple[str, ...]:
    return tuple(dict.fromkeys(CITATION.findall(text)))


class AuditOfflineDrafter:
    """Cite each piece of evidence, then conclude with the basis for the conclusion."""

    name = "audit-offline"

    def draft(self, engagement: Engagement, sample: Sample, attribute: Attribute,
              evidence: list[AuditEvidence]) -> AuditDraft:
        facts = " ".join(cite_sentences(x.text, x.id) for x in evidence)
        finding = attribute.reperform(sample, evidence, engagement)
        anchor = evidence[0].id if evidence else "A-00"
        conclusion = f"Conclusion: {PHRASE_FOR[finding.outcome]}, {finding.basis} [{anchor}]."
        text = f"{facts} {conclusion}".strip()
        return AuditDraft(text=text, drafter=self.name, citations=citations_in(text))


class AuditClaudeDrafter:
    """Write the test result with Claude, constrained to the evidence for this sample."""

    def __init__(self, model: str | None = None, client=None, max_tokens: int | None = None):
        self.model = model or os.getenv("QDRAFT_MODEL", "claude-sonnet-5-5")
        self.max_tokens = max_tokens or default_max_tokens()
        self._client = client
        self.name = f"claude:{self.model}"
        self.system_prompt = AUDIT_SYSTEM_PROMPT

    @property
    def client(self):
        if self._client is None:
            try:
                import anthropic
            except ImportError as exc:  # pragma: no cover - exercised only without the extra
                raise RuntimeError('Install the LLM extra first: pip install -e ".[llm]"') from exc
            self._client = anthropic.Anthropic()
        return self._client

    @staticmethod
    def build_user_message(engagement: Engagement, sample: Sample, attribute: Attribute,
                           evidence: list[AuditEvidence]) -> str:
        passages = "\n".join(f"[{x.id}] ({x.date}, {x.source}) {x.text}" for x in evidence) or "(none provided)"
        return (f"Control {engagement.control_id}: {engagement.control}\n"
                f"Sample: {sample.id}, quarter ended {sample.quarter_end}\n"
                f"Test {attribute.id}, {attribute.name}: {attribute.rule(sample, engagement)}\n\n"
                f"Evidence passages:\n{passages}\n\nDraft the test result.")

    def draft(self, engagement: Engagement, sample: Sample, attribute: Attribute,
              evidence: list[AuditEvidence]) -> AuditDraft:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=self.system_prompt,
            messages=[{"role": "user", "content": self.build_user_message(engagement, sample, attribute, evidence)}],
        )
        text = response_text(response)
        return AuditDraft(text=text, drafter=self.name, citations=citations_in(text),
                          stop_reason=getattr(response, "stop_reason", None))


class AuditChaosDrafter:
    """Inject audit drafting errors. Every exception is falsely cleared; other items get a fault every Nth draft."""

    FAULTS = ("wrong_citation", "judgment", "uncited_claim")

    def __init__(self, inner, every: int = 2):
        self.inner = inner
        self.every = every
        self.name = f"chaos({inner.name})"
        self.injected: dict[str, str] = {}  # item id -> fault
        self._count = 0

    def draft(self, engagement, sample, attribute, evidence) -> AuditDraft:
        base = self.inner.draft(engagement, sample, attribute, evidence)
        item = f"{sample.id}-{attribute.id}"
        text = base.text
        if "Conclusion: Exception noted" in text:
            # The most dangerous error in audit: clearing an exception.
            text = text.replace("Conclusion: Exception noted", "Conclusion: No exception noted")
            fault = "false_clear"
        else:
            self._count += 1
            if self._count % self.every or not base.citations:
                return base
            fault = self.FAULTS[(self._count // self.every - 1) % len(self.FAULTS)]
            if fault == "wrong_citation":
                text = text.replace(f"[{base.citations[0]}]", "[A-99]", 1)
            elif fault == "judgment":
                text = f"{text} This is not a significant deficiency [{base.citations[0]}]."
            else:
                text = f"{text} Management confirmed all remaining access was appropriate."
        self.injected[item] = fault
        return AuditDraft(text=text, drafter=self.name, citations=citations_in(text))


EXPECTED_CHECK = {
    "false_clear": "CONCLUSION_CONFLICT",
    "wrong_citation": "UNKNOWN_CITATION",
    "judgment": "JUDGMENT_OVERREACH",
    "uncited_claim": "UNCITED_CLAIM",
}
