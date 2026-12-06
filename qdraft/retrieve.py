"""Small, dependency-free BM25 retrieval over the evidence library.

Deliberately simple: the point of the demo is the verification gate and the
evaluation loop, not the search engine. Swap in embeddings if you need to.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from .models import Evidence

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does", "for", "from", "how",
    "in", "is", "it", "its", "of", "on", "or", "our", "that", "the", "their", "this", "to", "us",
    "we", "what", "when", "which", "who", "will", "with", "you", "your", "have", "has", "any",
    "describe", "please", "provide", "share", "there", "they", "been", "used", "use",
}


def _stem(token: str) -> str:
    # Light suffix stripping so "encrypted"/"encryption" and "reviews"/"reviewed" meet.
    if len(token) <= 4:
        return token
    for suffix in ("ation", "ion", "ing", "ed"):
        if token.endswith(suffix) and len(token) - len(suffix) >= 4:
            return token[: -len(suffix)]
    if token.endswith(("sses", "shes", "ches", "xes")):
        return token[:-2]
    if token.endswith("ies"):
        return token[:-3] + "y"
    if token.endswith("s") and not token.endswith("ss"):
        return token[:-1]
    return token


def tokenize(text: str) -> list[str]:
    return [_stem(t) for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]


@dataclass(frozen=True)
class Hit:
    evidence: Evidence
    score: float


class EvidenceIndex:
    def __init__(self, evidence: list[Evidence], k1: float = 1.5, b: float = 0.75):
        self.evidence = evidence
        self.k1, self.b = k1, b
        docs = [tokenize(e.search_text) for e in evidence]
        self._tf = [Counter(d) for d in docs]
        self._len = [len(d) for d in docs]
        self._avgdl = sum(self._len) / max(len(docs), 1)
        df = Counter()
        for d in docs:
            df.update(set(d))
        n = len(docs)
        self._idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def search(self, query: str, k: int = 3) -> list[Hit]:
        terms = set(tokenize(query))
        scored = []
        for i, tf in enumerate(self._tf):
            s = 0.0
            for t in terms:
                f = tf.get(t)
                if f:
                    norm = f + self.k1 * (1 - self.b + self.b * self._len[i] / self._avgdl)
                    s += self._idf[t] * f * (self.k1 + 1) / norm
            if s > 0:
                scored.append(Hit(self.evidence[i], round(s, 3)))
        scored.sort(key=lambda h: h.score, reverse=True)
        return scored[:k]

    def get(self, evidence_id: str) -> Evidence | None:
        return next((e for e in self.evidence if e.id == evidence_id), None)
