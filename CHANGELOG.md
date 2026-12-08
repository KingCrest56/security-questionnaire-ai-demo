# Changelog

## 0.2.1 (2026-12-07)

- **Sign-off.** `qdraft audit --preparer NAME --prepared-on YYYY-MM-DD` fills in the workpaper's "Prepared by" line. The date must be in ISO format, so it cannot be misread as July 12. The reviewer line stays blank for the person who signs off.

## 0.2.0 (2026-12-07)

The same gate, applied to audit work, with the evidence a reviewer needs to trust it.

- **Audit scenario.** `qdraft audit` drafts the results of an ITGC user access review test for a workpaper and re-performs every test from the evidence before anything goes in. New checks: `CONCLUSION_CONFLICT`, `NO_CONCLUSION`, `JUDGMENT_OVERREACH`, `MISSING_EVIDENCE` and `EXCEPTION_FOUND`. The conclusion on the control always goes to the auditor.
- **A workpaper a reviewer would recognize.** Objective, procedures (population, attributes, IPE and re-performance), results, the conclusion left to the auditor, and a sign-off block.
- **Audit evaluation.** Missed exceptions and conclusions without reliable evidence must be zero. A chaos drafter falsely clears every exception to prove the gate catches it, and CI runs both.
- **Model, process or judgment.** Every reason the gate gives is classified, so each routed item points to the right fix. A test fails if a new check ships without a class.
- **Run records.** `run-record.json` records the drafter, model, prompt fingerprint, input fingerprints, thresholds and every decision.
- **Reviewer sign-off.** `answers.csv` has columns for the reviewer to accept, edit or reject each draft.
- **Docs.** [ARCHITECTURE.md](ARCHITECTURE.md) and [ACCEPTANCE.md](ACCEPTANCE.md).

## 0.1.0

- Evidence-grounded questionnaire drafting: BM25 retrieval over approved statements, offline and Claude drafters, a six-check verification gate, a known-answer evaluation where unsafe auto-answers must be zero, and a chaos drafter that proves the gate catches injected errors.
