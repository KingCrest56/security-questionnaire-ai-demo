# Changelog

## 0.2.5 (2026-12-08)

Findings from the third real-model run (`claude-sonnet-5-5`: 5 of 16 drafted, no missed exceptions, 8 clear items sent to the auditor). The full story is in [docs/real-model-runs.md](docs/real-model-runs.md).

- **The control now names who reviews the reviewer.** After 0.2.4 the workbooks said the CFO reviewed the reviewer's own account, but the control description listed only the Controller and Assistant Controller. Read literally, the CFO was unauthorized, and the model called an exception in all four quarters. The control and the engagement policy (`own_access_reviewer_roles`) now name the CFO, each workbook records the CFO's decision, and the reviewer test treats any other reviewer of the reviewer's account as an exception.
- **The model's own slips stay counted.** Four drafts left a short sentence uncited. The prompt is unchanged, so runs stay comparable.

## 0.2.4 (2026-12-08)

Two findings from the second real-model run (`claude-sonnet-5-5`: 8 of 16 drafted, no missed exceptions, 5 clear items sent to the auditor):

- **Citations after the full stop now count.** The model wrote "...deadline. [A-02]", which cites the sentence before it, and the checker read that sentence as uncited (Q1-A1, Q3-A1). A tool limitation, not a model error.
- **The answer key missed a question the model asked.** The evidence said the Controller reviewed all 42 accounts but did not review their own, so who did? The model would not conclude on the population test (Q1-A3, Q2-A3, Q3-A3); an experienced auditor would ask the same. Each quarter's signed workbook now records that the CFO reviewed the reviewer's own account, and the reviewer test (A2) now requires evidence of who reviewed it: without it the result is an evidence gap, not a pass. Account counts and the published offline results are unchanged.

## 0.2.3 (2026-12-08)

- **Room for the model to think.** The first real-model run (`claude-sonnet-5-5`) used a 400-token output limit. Current Claude models think before answering, and thinking counts toward that limit: 14 of 16 drafts came back empty or cut off mid-sentence. The gate let nothing unsafe through (no missed exceptions, both exceptions flagged, the evidence gap held), but 11 clear items went to the auditor for nothing. Model drafters now default to 4,096 tokens (`QDRAFT_MAX_TOKENS`, also a workflow input), skip thinking blocks, and record the API's stop reason and the limit in the run record.
- **`TRUNCATED_DRAFT` (model).** A draft cut off by the output limit is flagged as a configuration problem. In the questionnaire scenario an empty, cut-off draft was previously reported as `NO_EVIDENCE`, a process problem: exactly the model-versus-process mix-up the taxonomy exists to prevent.

## 0.2.2 (2026-12-08)

- **Reviewer log.** `qdraft audit --out` writes a blank `reviewer-log.csv`, and `answers.csv` gains a `reviewer_minutes` column. After review, `qdraft review` checks the log, adds each decision (accept, edit or reject) to the run record, and reports reviewer minutes, edits, rejections, days to sign-off, and every draft the reviewer had to change after it passed the gate. The gate measures safety; this measures whether the tool saves time. No reviewer times are estimated or invented: the published logs are blank.
- **Real model run in one click.** A manually triggered workflow drafts the audit test results with Claude, runs the same gate and evaluation, and pushes the results to a branch for review. It needs a repository secret named `ANTHROPIC_API_KEY`. The same path is tested in CI with a stub client.
- **Reproducible samples.** `scripts/regenerate-samples.sh` rebuilds every published sample, and tests fail if the published run records, workpaper or answer pack differ from what the current code produces.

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
