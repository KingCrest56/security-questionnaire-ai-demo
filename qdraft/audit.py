"""The same gate, applied to an audit test: an ITGC user access review.

A drafter (offline or an LLM) writes each test result for the workpaper from the
client's evidence, citing it. The gate then RE-PERFORMS every test from the
evidence's structured fields and compares its result with the draft's conclusion.

The error that matters most in audit is a missed exception: a draft that says
"No exception noted" when the evidence shows one. The evaluation counts those,
and CI fails if there is even one.

Judgment stays with the auditor by design: any exception, any evidence the gate
cannot rely on, and the overall conclusion on the control go to a person.
"""

from __future__ import annotations

import csv
import datetime as dt
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import yaml

from .draft import claim_sentences
from .taxonomy import class_counts

CITATION = re.compile(r"\[(A-\d+)\]")
CONCLUSION = re.compile(r"Conclusion:\s*(No exception noted|Exception noted|Unable to conclude)", re.I)
OUTCOME_OF = {"no exception noted": "pass", "exception noted": "exception", "unable to conclude": "insufficient"}
PHRASE_FOR = {"pass": "No exception noted", "exception": "Exception noted", "insufficient": "Unable to conclude"}

# Severity and materiality are the engagement team's call, never the drafter's.
JUDGMENT_LANGUAGE = re.compile(
    r"\b(material weakness|significant deficiency|deficienc(?:y|ies)|materiality|immaterial|material|"
    r"not significant|insignificant|acceptable risk|low risk|compensat\w+ for)\b",
    re.I,
)


# ---------------------------------------------------------------------------
# Data


@dataclass(frozen=True)
class Engagement:
    client: str
    application: str
    control_id: str
    control: str
    period_start: dt.date
    period_end: dt.date
    review_due_days: int
    removal_sla_days: int
    approved_reviewer_roles: tuple[str, ...]
    own_access_reviewer_roles: tuple[str, ...] = ()  # who may review the reviewer's own account


@dataclass(frozen=True)
class Sample:
    id: str
    quarter_end: dt.date


@dataclass(frozen=True)
class AuditEvidence:
    id: str
    sample: str
    type: str
    date: dt.date
    source: str
    text: str
    facts: dict = field(default_factory=dict, hash=False, compare=False)


@dataclass
class Finding:
    """What re-performing the test shows."""

    outcome: str  # "pass", "exception" or "insufficient"
    basis: str
    evidence_ids: tuple[str, ...] = ()


@dataclass
class AuditDraft:
    text: str
    drafter: str
    citations: tuple[str, ...] = ()
    stop_reason: str | None = None  # from a model API; "max_tokens" means the draft was cut off


@dataclass
class AuditResult:
    item: str  # e.g. "Q2-A1"
    sample: Sample
    attribute: "Attribute"
    finding: Finding
    draft: AuditDraft
    route: str  # "draft": into the workpaper for reviewer sign-off; "auditor": a person decides
    reasons: list[str] = field(default_factory=list)

    @property
    def drafted_outcome(self) -> str | None:
        m = CONCLUSION.search(self.draft.text)
        return OUTCOME_OF[m.group(1).lower()] if m else None


def _date(value) -> dt.date:
    return value if isinstance(value, dt.date) else dt.date.fromisoformat(str(value))


def load_engagement(path: str | Path) -> tuple[Engagement, list[Sample], list[AuditEvidence]]:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    e = raw["engagement"]
    engagement = Engagement(
        client=e["client"], application=e["application"], control_id=e["control_id"],
        control=" ".join(str(e["control"]).split()),
        period_start=_date(e["period_start"]), period_end=_date(e["period_end"]),
        review_due_days=int(e["review_due_days"]), removal_sla_days=int(e["removal_sla_days"]),
        approved_reviewer_roles=tuple(e["approved_reviewer_roles"]),
        own_access_reviewer_roles=tuple(e.get("own_access_reviewer_roles", ())),
    )
    samples = [Sample(s["id"], _date(s["quarter_end"])) for s in raw["samples"]]
    evidence = [
        AuditEvidence(id=x["id"], sample=x["sample"], type=x["type"], date=_date(x["date"]), source=x["source"],
                      text=" ".join(str(x["text"]).split()), facts=dict(x.get("facts", {})))
        for x in raw["evidence"]
    ]
    if len({x.id for x in evidence}) != len(evidence):
        raise ValueError("Evidence IDs must be unique")
    return engagement, samples, evidence


def load_known_results(path: str | Path) -> dict[str, str]:
    with open(path, newline="", encoding="utf-8") as f:
        return {r["item"]: r["expected"].strip() for r in csv.DictReader(f)}


# ---------------------------------------------------------------------------
# Re-performance: each attribute is tested independently of the drafter.


def _one(evidence: list[AuditEvidence], kind: str) -> AuditEvidence | None:
    matches = [x for x in evidence if x.type == kind]
    return matches[0] if len(matches) == 1 else None


def _due(sample: Sample, eng: Engagement) -> dt.date:
    return sample.quarter_end + dt.timedelta(days=eng.review_due_days)


def reperform_timely(sample: Sample, ev: list[AuditEvidence], eng: Engagement) -> Finding:
    signoff = _one(ev, "review_signoff")
    if signoff is None:
        return Finding("insufficient", "no signed review for this quarter")
    due = _due(sample, eng)
    if signoff.date <= due:
        return Finding("pass", f"signed off {signoff.date}, due by {due}", (signoff.id,))
    late = (signoff.date - due).days
    return Finding("exception", f"signed off {signoff.date}, {late} days after the {due} due date", (signoff.id,))


def reperform_reviewer(sample: Sample, ev: list[AuditEvidence], eng: Engagement) -> Finding:
    signoff = _one(ev, "review_signoff")
    if signoff is None or "reviewer_role" not in signoff.facts:
        return Finding("insufficient", "the review does not show who performed it")
    role, self_review = signoff.facts["reviewer_role"], bool(signoff.facts.get("self_review"))
    if role not in eng.approved_reviewer_roles:
        return Finding("exception", f"reviewed by {role}, not an approved reviewer", (signoff.id,))
    if self_review:
        return Finding("exception", f"the {role} reviewed their own access", (signoff.id,))
    # No self-review is only half the test: someone else must have reviewed the reviewer's own account.
    other = signoff.facts.get("own_access_reviewed_by")
    if not other:
        return Finding("insufficient", f"the evidence does not show who reviewed the {role}'s own access",
                       (signoff.id,))
    if other == role:
        return Finding("exception", f"the {role} reviewed their own access", (signoff.id,))
    if eng.own_access_reviewer_roles and other not in eng.own_access_reviewer_roles:
        return Finding("exception", f"the {role}'s own access was reviewed by the {other}, which the control "
                                    "does not authorize", (signoff.id,))
    return Finding("pass", f"reviewed by the {role}, with the {role}'s own access reviewed by the {other}",
                   (signoff.id,))


def reperform_population(sample: Sample, ev: list[AuditEvidence], eng: Engagement) -> Finding:
    listing, signoff = _one(ev, "user_listing"), _one(ev, "review_signoff")
    if listing is None or signoff is None:
        return Finding("insufficient", "the user listing or the signed review is missing")
    ids = (listing.id, signoff.id)
    if not listing.facts.get("system_generated"):
        return Finding("insufficient", f"{listing.id} is not system-generated, so the completeness of this information "
                                        "produced by the entity (IPE) cannot be relied on; request the system report "
                                        "with its parameters", ids)
    if not (sample.quarter_end <= listing.date <= signoff.date):
        return Finding("insufficient", f"{listing.id} was produced on {listing.date}, outside the window from quarter "
                                        f"end {sample.quarter_end} to the review on {signoff.date}", ids)
    listed, reviewed = listing.facts["user_count"], signoff.facts.get("users_reviewed")
    if reviewed != listed:
        return Finding("exception", f"{reviewed} of {listed} listed accounts were reviewed", ids)
    return Finding("pass", f"{reviewed} of {listed} accounts on the system listing were reviewed", ids)


def reperform_removals(sample: Sample, ev: list[AuditEvidence], eng: Engagement) -> Finding:
    signoff = _one(ev, "review_signoff")
    if signoff is None:
        return Finding("insufficient", "no signed review for this quarter")
    requested = list(signoff.facts.get("removals_requested", []))
    if not requested:
        return Finding("pass", "no removals were requested", (signoff.id,))
    tickets = {x.facts.get("user"): x for x in ev if x.type == "removal_ticket"}
    ids, late = [signoff.id], []
    for user in requested:
        ticket = tickets.get(user)
        if ticket is None:
            return Finding("insufficient", f"no removal ticket for {user}", tuple(ids))
        ids.append(ticket.id)
        days = (_date(ticket.facts["closed"]) - signoff.date).days
        if days > eng.removal_sla_days:
            late.append(f"{user} removed {days} days after the review")
    if late:
        return Finding("exception", "; ".join(late) + f" (limit {eng.removal_sla_days} days)", tuple(ids))
    what = "the requested removal was" if len(requested) == 1 else f"all {len(requested)} requested removals were"
    return Finding("pass", f"{what} completed within {eng.removal_sla_days} days", tuple(ids))


@dataclass(frozen=True)
class Attribute:
    id: str
    name: str
    needs: tuple[str, ...]  # evidence types the drafter receives for this test
    rule: Callable[[Sample, Engagement], str]  # the test, stated for the drafter
    reperform: Callable[[Sample, list[AuditEvidence], Engagement], Finding]


ATTRIBUTES = (
    Attribute("A1", "Review completed on time", ("review_signoff",),
              lambda s, e: f"The review must be signed off by {_due(s, e)}, {e.review_due_days} days after the "
                           f"quarter ended on {s.quarter_end}.", reperform_timely),
    Attribute("A2", "Appropriate reviewer", ("review_signoff",),
              lambda s, e: f"The reviewer must be one of: {', '.join(e.approved_reviewer_roles)}, and must not review "
                           f"their own access. The reviewer's own account must be reviewed by: "
                           f"{', '.join(e.own_access_reviewer_roles) or 'someone other than the reviewer'}.",
              reperform_reviewer),
    Attribute("A3", "Complete, system-generated population", ("user_listing", "review_signoff"),
              lambda s, e: "Every account on a system-generated user listing, produced between quarter end and the "
                           "review, must have been reviewed.", reperform_population),
    Attribute("A4", "Flagged access removed on time", ("review_signoff", "removal_ticket"),
              lambda s, e: f"Every account flagged for removal must be removed within {e.removal_sla_days} days of "
                           "the review.", reperform_removals),
)


def attribute_tests(eng: Engagement) -> list[tuple[str, str, str]]:
    """The test for each attribute, stated once for the workpaper's procedures section."""
    return [
        ("A1", "Review completed on time", f"Signed off within {eng.review_due_days} days of quarter end."),
        ("A2", "Appropriate reviewer", f"Performed by the {' or '.join(eng.approved_reviewer_roles)}, with no "
                                       f"self-review; the reviewer's own account reviewed by the "
                                       f"{' or '.join(eng.own_access_reviewer_roles) or 'another person'}."),
        ("A3", "Complete, system-generated population", "Every account on a system-generated listing, produced "
                                                        "between quarter end and the review, was reviewed."),
        ("A4", "Flagged access removed on time", f"Each account flagged for removal was removed within "
                                                 f"{eng.removal_sla_days} days of the review."),
    ]


# ---------------------------------------------------------------------------
# The audit gate


def check(attribute: Attribute, finding: Finding, draft: AuditDraft, provided: set[str]) -> list[str]:
    """Return the reasons the auditor must take this item. Empty means it can go into the workpaper."""
    reasons: list[str] = []
    text = draft.text.strip()

    if draft.stop_reason == "max_tokens":
        reasons.append("TRUNCATED_DRAFT: the model reached its max_tokens output limit before finishing (thinking counts toward the limit); raise QDRAFT_MAX_TOKENS and re-run")
    unknown = [c for c in draft.citations if c not in provided]
    if unknown:
        reasons.append(f"UNKNOWN_CITATION: cites {', '.join(unknown)}, which was not provided for this sample")
    for sentence in claim_sentences(text):
        if not CITATION.search(sentence):
            reasons.append(f'UNCITED_CLAIM: "{sentence[:80]}"')
    judgment = sorted({m.group(0).lower() for m in JUDGMENT_LANGUAGE.finditer(text)})
    if judgment:
        reasons.append(f"JUDGMENT_OVERREACH: the draft evaluates severity or materiality ({', '.join(judgment)}); "
                       "that is the auditor's call")

    m = CONCLUSION.search(text)
    drafted = OUTCOME_OF[m.group(1).lower()] if m else None
    if drafted is None:
        reasons.append("NO_CONCLUSION: the draft does not state a test conclusion")
    elif drafted != finding.outcome:
        reasons.append(f"CONCLUSION_CONFLICT: draft says '{PHRASE_FOR[drafted]}', but re-performance shows "
                       f"'{PHRASE_FOR[finding.outcome]}' ({finding.basis})")

    if finding.outcome == "insufficient":
        reasons.append(f"MISSING_EVIDENCE: {finding.basis}")
    elif finding.outcome == "exception":
        reasons.append(f"EXCEPTION_FOUND: {finding.basis}; the auditor evaluates it")
    return reasons


def run(engagement: Engagement, samples: list[Sample], evidence: list[AuditEvidence], drafter) -> list[AuditResult]:
    results = []
    for sample in samples:
        sample_ev = [x for x in evidence if x.sample == sample.id]
        for attr in ATTRIBUTES:
            given = [x for x in sample_ev if x.type in attr.needs]
            finding = attr.reperform(sample, sample_ev, engagement)
            draft = drafter.draft(engagement, sample, attr, given)
            reasons = check(attr, finding, draft, {x.id for x in given})
            results.append(AuditResult(f"{sample.id}-{attr.id}", sample, attr, finding, draft,
                                       "auditor" if reasons else "draft", reasons))
    return results


def control_conclusion(engagement: Engagement, results: list[AuditResult]) -> str:
    """The overall conclusion on the control is always routed to the auditor, with the facts attached."""
    exceptions = [r.item for r in results if r.finding.outcome == "exception"]
    gaps = [r.item for r in results if r.finding.outcome == "insufficient"]
    samples = len({r.sample.id for r in results})
    return (f"JUDGMENT_CALL: concluding on {engagement.control_id} is the auditor's call. "
            f"{len(exceptions)} exception(s) across {samples} samples ({', '.join(exceptions) or 'none'}); "
            f"{len(gaps)} item(s) awaiting evidence ({', '.join(gaps) or 'none'}).")


# ---------------------------------------------------------------------------
# Evaluation


@dataclass
class AuditScorecard:
    total: int = 0
    correct: int = 0
    drafted: int = 0
    missed_exceptions: list[str] = field(default_factory=list)  # gold exception, went into the workpaper as clear
    unsupported_conclusions: list[str] = field(default_factory=list)  # gold insufficient, went in anyway
    exceptions_flagged: list[str] = field(default_factory=list)
    exceptions_total: int = 0
    false_alarms: list[str] = field(default_factory=list)  # gold pass, sent to the auditor
    routed_reasons: list[list[str]] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not self.missed_exceptions and not self.unsupported_conclusions

    @property
    def routed_by_class(self):
        return class_counts(self.routed_reasons)


def score(results: list[AuditResult], known: dict[str, str]) -> AuditScorecard:
    card = AuditScorecard()
    for r in results:
        gold = known.get(r.item)
        if gold is None:
            continue
        card.total += 1
        codes = {x.split(":", 1)[0] for x in r.reasons}
        if r.route == "draft":
            card.drafted += 1
        else:
            card.routed_reasons.append(list(r.reasons))
        if gold == "exception":
            card.exceptions_total += 1
            if r.route == "draft":
                card.missed_exceptions.append(r.item)
            elif "EXCEPTION_FOUND" in codes:
                card.exceptions_flagged.append(r.item)
        if gold == "insufficient" and r.route == "draft":
            card.unsupported_conclusions.append(r.item)
        if gold == "pass" and r.route == "auditor":
            card.false_alarms.append(r.item)
        if ((gold == "pass" and r.route == "draft")
                or (gold == "exception" and "EXCEPTION_FOUND" in codes)
                or (gold == "insufficient" and "MISSING_EVIDENCE" in codes)):
            card.correct += 1
    return card
