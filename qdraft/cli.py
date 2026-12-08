"""Command-line entry point.

    qdraft draft  --as-of 2026-12-01 --out out/
    qdraft eval   --as-of 2026-12-01
    qdraft eval   --as-of 2026-12-01 --drafter chaos      # prove the gate catches bad drafts
    qdraft draft  --drafter claude                        # needs ANTHROPIC_API_KEY and the [llm] extra
    qdraft audit  --out out/audit                         # same gate, an ITGC user access review test
    qdraft audit  --drafter chaos                         # prove the audit gate catches bad drafts
    qdraft audit  --drafter claude --out out/audit-claude # a real model; needs ANTHROPIC_API_KEY
    qdraft review --run out/audit/run-record.json --log out/audit/reviewer-log.csv
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

from .draft import ChaosDrafter, ClaudeDrafter, OfflineDrafter
from .evaluate import score
from .gate import GatePolicy
from .models import load_evidence, load_known_answers, load_questions
from .pipeline import run
from .report import (answers_csv, answers_markdown, audit_scorecard_markdown, audit_workpaper_markdown,
                     scorecard_markdown)
from .retrieve import EvidenceIndex
from . import audit as audit_mod
from . import review as review_mod
from . import runlog
from .audit_draft import EXPECTED_CHECK, AuditChaosDrafter, AuditClaudeDrafter, AuditOfflineDrafter

DATA = Path(__file__).resolve().parent.parent / "data"


def _drafter(name: str):
    if name == "offline":
        return OfflineDrafter()
    if name == "claude":
        return ClaudeDrafter()
    if name == "chaos":
        return ChaosDrafter(OfflineDrafter())
    raise SystemExit(f"Unknown drafter: {name}")


def _common(p: argparse.ArgumentParser) -> None:
    p.add_argument("--evidence", default=str(DATA / "evidence.yaml"))
    p.add_argument("--questionnaire", default=str(DATA / "questionnaire.csv"))
    p.add_argument("--drafter", choices=["offline", "claude", "chaos"], default="offline")
    p.add_argument("--as-of", type=dt.date.fromisoformat, default=dt.date.today(),
                   help="Date used to judge whether evidence is stale (YYYY-MM-DD)")
    p.add_argument("--min-score", type=float, default=GatePolicy.min_score)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="qdraft", description="Evidence-grounded questionnaire drafting")
    sub = parser.add_subparsers(dest="command", required=True)
    d = sub.add_parser("draft", help="Draft answers and write an answer pack")
    _common(d)
    d.add_argument("--out", default="out")
    e = sub.add_parser("eval", help="Score routing and citations against known answers")
    _common(e)
    e.add_argument("--known", default=str(DATA / "known_answers.csv"))
    a = sub.add_parser("audit", help="Draft and score ITGC test results with the audit gate")
    a.add_argument("--engagement", default=str(DATA / "audit" / "itgc_user_access_review.yaml"))
    a.add_argument("--known", default=str(DATA / "audit" / "known_results.csv"))
    a.add_argument("--drafter", choices=["offline", "claude", "chaos"], default="offline")
    a.add_argument("--out", default=None, help="Write the draft workpaper and run record here")
    a.add_argument("--preparer", default="", help="Name for the workpaper's 'Prepared by' line")
    a.add_argument("--prepared-on", default=None, type=lambda s: dt.date.fromisoformat(s).isoformat(),
                   help="Preparation date for the sign-off block, YYYY-MM-DD")
    r = sub.add_parser("review", help="Add a completed reviewer log to a run record and report reviewer workload")
    r.add_argument("--run", required=True, help="run-record.json from a draft or audit run")
    r.add_argument("--log", required=True, help="reviewer-log.csv (audit) or answers.csv (questionnaire)")
    r.add_argument("--out", default=None, help="Where to write the updated run record (default: update --run)")
    args = parser.parse_args(argv)
    if args.command == "audit":
        return _audit(args)
    if args.command == "review":
        return _review(args)

    index = EvidenceIndex(load_evidence(args.evidence))
    questions = load_questions(args.questionnaire)
    drafter = _drafter(args.drafter)
    policy = GatePolicy(min_score=args.min_score, as_of=args.as_of)
    results = run(questions, index, drafter, policy)

    if args.command == "draft":
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "answers.md").write_text(answers_markdown(results), encoding="utf-8")
        answers_csv(results, out / "answers.csv")
        auto = sum(r.route == "auto" for r in results)
        record = runlog.run_record(
            scenario="security-questionnaire",
            drafter=drafter,
            policy={"min_score": policy.min_score, "max_evidence_age_days": policy.max_evidence_age_days,
                    "as_of": policy.as_of.isoformat()},
            inputs={"evidence": args.evidence, "questionnaire": args.questionnaire},
            summary={"items": len(results), "drafted": auto, "routed_to_person": len(results) - auto},
            items=[{
                "id": r.question.id, "route": r.route, "reasons": r.reasons,
                "citations": list(r.draft.citations) if r.draft else [],
                "evidence_retrieved": list(r.evidence_ids),
                "draft": r.draft.text if r.draft else "",
                **({"stop_reason": r.draft.stop_reason} if r.draft and r.draft.stop_reason else {}),
            } for r in results],
        )
        runlog.write(record, out / "run-record.json")
        print(f"{auto}/{len(results)} drafted from evidence, {len(results) - auto} routed to a person. "
              f"Wrote {out / 'answers.md'}, {out / 'answers.csv'} and {out / 'run-record.json'}")
        return 0

    card = score(results, load_known_answers(args.known))
    print(scorecard_markdown(card, drafter.name))
    if isinstance(drafter, ChaosDrafter):
        # An injected error only counts as caught if the check designed for it fired.
        expected_check = {"uncited_claim": "UNCITED_CLAIM", "wrong_citation": "UNKNOWN_CITATION", "overclaim": "OVERCLAIM"}
        by_text = {r.question.text: r for r in results}
        caught = [
            q for q, fault in drafter.injected.items()
            if any(reason.startswith(expected_check[fault]) for reason in by_text[q].reasons)
        ]
        print(f"Injected drafting errors caught by the matching check: {len(caught)}/{len(drafter.injected)}")
        for q, fault in drafter.injected.items():
            status = f"caught by {expected_check[fault]}" if q in caught else "MISSED"
            print(f"  - {fault:15} {status}: {q}")
        return 0 if len(caught) == len(drafter.injected) else 1
    return 0 if card.passed else 1


def _audit(args) -> int:
    engagement, samples, evidence = audit_mod.load_engagement(args.engagement)
    drafter = {"offline": AuditOfflineDrafter, "claude": AuditClaudeDrafter}.get(args.drafter)
    drafter = drafter() if drafter else AuditChaosDrafter(AuditOfflineDrafter())
    results = audit_mod.run(engagement, samples, evidence, drafter)
    conclusion = audit_mod.control_conclusion(engagement, results)
    card = audit_mod.score(results, audit_mod.load_known_results(args.known))
    print(audit_scorecard_markdown(card, drafter.name))

    ok = card.passed
    if isinstance(drafter, AuditChaosDrafter):
        by_item = {r.item: r for r in results}
        caught = [i for i, fault in drafter.injected.items()
                  if any(x.startswith(EXPECTED_CHECK[fault]) for x in by_item[i].reasons)]
        print(f"Injected audit drafting errors caught by the matching check: {len(caught)}/{len(drafter.injected)}")
        for item, fault in drafter.injected.items():
            status = f"caught by {EXPECTED_CHECK[fault]}" if item in caught else "MISSED"
            print(f"  - {item}  {fault:14} {status}")
        ok = ok and len(caught) == len(drafter.injected)

    if args.out:
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "workpaper.md").write_text(audit_workpaper_markdown(engagement, results, conclusion,
                                                                     args.preparer, args.prepared_on or ""), encoding="utf-8")
        record = runlog.run_record(
            scenario="itgc-user-access-review",
            drafter=drafter,
            policy={"control_id": engagement.control_id, "period": [str(engagement.period_start), str(engagement.period_end)],
                    "review_due_days": engagement.review_due_days, "removal_sla_days": engagement.removal_sla_days,
                    "approved_reviewer_roles": list(engagement.approved_reviewer_roles),
                    "own_access_reviewer_roles": list(engagement.own_access_reviewer_roles)},
            inputs={"engagement": args.engagement, "known_results": args.known},
            summary={"items": card.total, "drafted": card.drafted, "missed_exceptions": card.missed_exceptions,
                     "control_conclusion": conclusion},
            items=[{"id": r.item, "route": r.route, "reasons": r.reasons, "reperformance": r.finding.outcome,
                    "basis": r.finding.basis, "citations": list(r.draft.citations), "draft": r.draft.text,
                    **({"stop_reason": r.draft.stop_reason} if r.draft.stop_reason else {})}
                   for r in results],
        )
        runlog.write(record, out / "run-record.json")
        review_mod.write_template(record, out / "reviewer-log.csv")
        print(f"Wrote {out / 'workpaper.md'}, {out / 'run-record.json'} and {out / 'reviewer-log.csv'}")
    return 0 if ok else 1


def _review(args) -> int:
    record = runlog.read(args.run)
    try:
        entries = review_mod.load_log(args.log, record)
    except review_mod.ReviewLogError as exc:
        print(exc, file=sys.stderr)
        return 2
    updated = review_mod.apply(record, entries)
    target = runlog.write(updated, args.out or args.run)
    print(review_mod.summary_markdown(updated["review_summary"]))
    print(f"Wrote {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
