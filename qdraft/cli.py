"""Command-line entry point.

    qdraft draft  --as-of 2026-12-01 --out out/
    qdraft eval   --as-of 2026-12-01
    qdraft eval   --as-of 2026-12-01 --drafter chaos      # prove the gate catches bad drafts
    qdraft draft  --drafter claude                        # needs ANTHROPIC_API_KEY and the [llm] extra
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
from .report import answers_csv, answers_markdown, scorecard_markdown
from .retrieve import EvidenceIndex
from . import runlog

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
    args = parser.parse_args(argv)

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


if __name__ == "__main__":
    sys.exit(main())
