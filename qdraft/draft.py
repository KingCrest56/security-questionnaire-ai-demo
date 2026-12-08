"""Drafters turn a question plus retrieved evidence into a cited draft answer.

- OfflineDrafter: extractive, deterministic, no API key. Used in CI.
- ClaudeDrafter: asks an Anthropic Claude model to compose the answer from the
  evidence only, citing an evidence ID on every sentence.
- ChaosDrafter: wraps another drafter and injects the mistakes LLMs make
  (uncited claims, wrong citations, overclaiming) so you can prove the gate catches them.
"""

from __future__ import annotations

import os
import re
from typing import Protocol

from .models import Draft
from .retrieve import Hit, tokenize

CITATION = re.compile(r"\[(E-\d+)\]")
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")
# "...deadline. [A-02] The workbook..." cites the sentence before it. Move such citations inside
# the full stop before splitting, so a citation placed after the punctuation still counts.
TRAILING_CITATIONS = re.compile(r"([.!?])((?:\s*\[[A-Z]-\d+\])+)")

SYSTEM_PROMPT = """You draft answers to customer security questionnaires for {company}.
Rules:
- Use ONLY the evidence passages provided. Do not use outside knowledge.
- End every sentence with the ID of the passage that supports it, in square brackets, e.g. [E-02].
- Do not add commitments, numbers, timeframes or scope that the evidence does not state.
- If the evidence does not answer the question, reply with exactly: INSUFFICIENT_EVIDENCE
- Plain, customer-facing English. At most three sentences."""


def claim_sentences(text: str) -> list[str]:
    """Split a draft into sentences for the citation check, keeping trailing citations attached."""
    moved = TRAILING_CITATIONS.sub(lambda m: m.group(2) + m.group(1), text.strip())
    return [s for s in SENTENCE_SPLIT.split(moved) if s]


def cite_sentences(text: str, evidence_id: str) -> str:
    """Attach a citation to every sentence of an approved statement."""
    out = []
    for sentence in SENTENCE_SPLIT.split(text.strip()):
        if not sentence:
            continue
        if sentence[-1] in ".!?":
            out.append(f"{sentence[:-1]} [{evidence_id}]{sentence[-1]}")
        else:
            out.append(f"{sentence} [{evidence_id}].")
    return " ".join(out)


def citations_in(text: str) -> tuple[str, ...]:
    return tuple(dict.fromkeys(CITATION.findall(text)))


class Drafter(Protocol):
    name: str

    def draft(self, question: str, hits: list[Hit]) -> Draft: ...


def relevant_sentences(question: str, statement: str, keep_ratio: float = 0.5) -> str:
    """Keep the sentences of an approved statement that address the question.

    A sentence is kept if it scores close to the best sentence, or if it covers a part
    of the question no stronger sentence covers (e.g. "backup" in "backup and DR testing").
    """
    q = set(tokenize(question))
    sentences = [s for s in SENTENCE_SPLIT.split(statement.strip()) if s]
    matched = [q & set(tokenize(s)) for s in sentences]
    best = max((len(m) for m in matched), default=0)
    if best == 0:
        return statement
    keep, covered = set(), set()
    for i in sorted(range(len(sentences)), key=lambda i: len(matched[i]), reverse=True):
        if matched[i] and (len(matched[i]) >= best * keep_ratio or matched[i] - covered):
            keep.add(i)
            covered |= matched[i]
    return " ".join(sentences[i] for i in sorted(keep))


class OfflineDrafter:
    """Answer with the relevant sentences of the best-matching approved statement, each cited."""

    name = "offline-extractive"

    def draft(self, question: str, hits: list[Hit]) -> Draft:
        if not hits:
            return Draft(text="", drafter=self.name, insufficient=True)
        top = hits[0].evidence
        text = cite_sentences(relevant_sentences(question, top.statement), top.id)
        return Draft(text=text, drafter=self.name, citations=citations_in(text))


# Current Claude models think before answering, and thinking counts toward max_tokens.
# A small limit cuts the answer off, so leave room for both.
DEFAULT_MAX_TOKENS = 4096


def default_max_tokens() -> int:
    return int(os.getenv("QDRAFT_MAX_TOKENS", DEFAULT_MAX_TOKENS))


def response_text(response) -> str:
    """The answer text only; thinking blocks are skipped."""
    return "".join(getattr(b, "text", "") for b in response.content if getattr(b, "type", "text") == "text").strip()


class ClaudeDrafter:
    """Compose an answer with Claude, constrained to the retrieved evidence."""

    def __init__(self, model: str | None = None, company: str = "AcmeHR", client=None, max_tokens: int | None = None):
        self.model = model or os.getenv("QDRAFT_MODEL", "claude-sonnet-5-5")
        self.company = company
        self.max_tokens = max_tokens or default_max_tokens()
        self._client = client
        self.name = f"claude:{self.model}"
        self.system_prompt = SYSTEM_PROMPT.format(company=company)  # fingerprinted in the run record

    @property
    def client(self):
        if self._client is None:
            try:
                import anthropic  # imported lazily so offline use needs no extra packages
            except ImportError as exc:  # pragma: no cover - exercised only without the extra
                raise RuntimeError('Install the LLM extra first: pip install -e ".[llm]"') from exc
            self._client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
        return self._client

    @staticmethod
    def build_user_message(question: str, hits: list[Hit]) -> str:
        passages = "\n\n".join(
            f"[{h.evidence.id}] {h.evidence.title}\n{h.evidence.statement}" for h in hits
        )
        return f"Question: {question}\n\nEvidence passages:\n{passages}\n\nDraft the answer."

    def draft(self, question: str, hits: list[Hit]) -> Draft:
        if not hits:
            return Draft(text="", drafter=self.name, insufficient=True)
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=self.system_prompt,
            messages=[{"role": "user", "content": self.build_user_message(question, hits)}],
        )
        text = response_text(response)
        stop = getattr(response, "stop_reason", None)
        if text == "INSUFFICIENT_EVIDENCE" and stop != "max_tokens":
            return Draft(text="", drafter=self.name, insufficient=True)
        return Draft(text=text, drafter=self.name, citations=citations_in(text), stop_reason=stop)


class ChaosDrafter:
    """Inject typical LLM failure modes into every Nth draft to test the gate."""

    FAULTS = ("uncited_claim", "wrong_citation", "overclaim")

    def __init__(self, inner: Drafter, every: int = 2):
        self.inner = inner
        self.every = every
        self.name = f"chaos({inner.name})"
        self.injected: dict[str, str] = {}  # question text -> fault injected
        self._count = 0

    def draft(self, question: str, hits: list[Hit]) -> Draft:
        base = self.inner.draft(question, hits)
        if base.insufficient or not base.text:
            return base
        self._count += 1
        if self._count % self.every:
            return base
        fault = self.FAULTS[(self._count // self.every - 1) % len(self.FAULTS)]
        if fault == "uncited_claim":
            text = base.text + " This control is also certified under ISO 27001."
        elif fault == "wrong_citation":
            text = base.text.replace(f"[{base.citations[0]}]", "[E-99]", 1)
        else:
            text = base.text + f" We guarantee this is always enforced [{base.citations[0]}]."
        self.injected[question] = fault
        return Draft(text=text, drafter=self.name, citations=citations_in(text))
