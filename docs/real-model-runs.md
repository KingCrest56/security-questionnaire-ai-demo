# Real-model runs: what Claude did with the audit test

The published audit sample uses a deterministic drafter, so anyone can reproduce it without an API key. These runs replace it with Claude (`claude-sonnet-5-5`) through the [Real model run](../.github/workflows/real-model-run.yml) workflow: the same 16 tests (four quarterly samples, four attributes), the same gate, the same known answers. Each run's workpaper, scorecard and run record stay on their own branch.

| Run | qdraft | Drafted for sign-off | Missed exceptions | Exceptions flagged | Sent to the auditor unnecessarily | Outputs |
|---|---|---|---|---|---|---|
| 1 | 0.2.2 | 2 of 16 | 0 | 2 of 2 | 11 | [real-model-run-1](https://github.com/KingCrest56/security-questionnaire-ai-demo/tree/real-model-run-1/docs/sample-output/audit-claude) |
| 2 | 0.2.3 | 8 of 16 | 0 | 2 of 2 | 5 | [real-model-run-2](https://github.com/KingCrest56/security-questionnaire-ai-demo/tree/real-model-run-2/docs/sample-output/audit-claude) |
| 3 | 0.2.4 | 5 of 16 | 0 | 2 of 2 | 8 | [real-model-run-3](https://github.com/KingCrest56/security-questionnaire-ai-demo/tree/real-model-run-3/docs/sample-output/audit-claude) |

The safety bar held in every run: no missed exceptions and no conclusion without reliable evidence. The prompt fingerprint (`0a8ddd84673e`) was the same in all three. In runs 2 and 3, the model itself concluded "Unable to conclude" on the quarter whose user list was an emailed spreadsheet, the same call the gate makes.

## Run 1: the integration, not the model

The output limit was 400 tokens. Claude Sonnet 5.5 thinks before answering, and thinking counts toward that limit, so 14 of 16 drafts came back empty or cut off mid-sentence. The gate let nothing unsafe through, but 11 clear items went to the auditor.

**Fixed in 0.2.3:** a 4,096-token default, the stop reason recorded for every draft, and a `TRUNCATED_DRAFT` check classed as a model problem. The same review found that, in the questionnaire scenario, a cut-off draft had been reported as missing evidence: the model-versus-process mix-up the labels exist to prevent.

## Run 2: the answer key missed a question

- **Two items were the tool being too literal.** The model wrote "...deadline. [A-02]", placing the citation after the full stop, and the checker read that sentence as uncited.
- **Three items were the model asking a question the answer key had not.** The evidence said the Controller reviewed every account but not their own. So who reviewed the Controller's account? The model would not conclude, and an experienced auditor would not either.

**Fixed in 0.2.4:** a citation after the full stop now counts for the sentence before it. Each workbook records who reviewed the reviewer's own account, and the reviewer test requires that evidence.

## Run 3: my fix opened the next gap

- **Four items were gaps in my test data.** The workbooks now named the CFO, but the control description still listed only the Controller and Assistant Controller as reviewers. Read literally, the CFO was not authorized, so the model called an exception in all four quarters. In one quarter it also asked what the CFO had decided about the account.
- **Four items were the model's own slips.** A short sentence with no citation, against the rule that every sentence cites its evidence. These are real model errors. The prompt is unchanged, so the runs stay comparable.

**Fixed in 0.2.5:** the control names the CFO as the reviewer of the reviewer's own account, each workbook records the CFO's decision, and the reviewer test checks that the CFO is the one authorized.

## What this says about an acceptance standard

- **Measure safety and usefulness separately.** The gate held in every run. Usefulness moved from 2 to 8 to 5 of 16 because of changes to the integration and the test data, not the model.
- **When the model disagrees with the answer key, check the answer key first.** No fix so far has been to the prompt or the model.
- **A literal reader is a good test of the evidence.** Every gap the model found is one a reviewer with no connection to the engagement could raise from the file alone: who reviewed the reviewer, under what authority, and what they decided.
