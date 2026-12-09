# qdraft: AI drafting with a gate that knows when to stop

[![ci](https://github.com/KingCrest56/security-questionnaire-ai-demo/actions/workflows/ci.yml/badge.svg)](https://github.com/KingCrest56/security-questionnaire-ai-demo/actions/workflows/ci.yml)

**AI drafts, evidence decides, and a person signs off.**

Customer security questionnaires repeat. Most answers already exist in a company's SOC 2 evidence, policies and Trust Center, yet every new questionnaire still lands on someone's desk. Using an LLM to draft answers is the obvious fix. The risk is just as obvious: a confident, fluent answer that commits the company to something it cannot prove.

This repository shows how I approach that problem. Drafting is the easy part. The value is in the **verification gate**, which decides which questions a person must answer, and in the **evaluation loop**, which proves the gate works before anyone relies on it.

The same pattern now runs on **audit work** too: drafting the results of an IT general control test for the workpaper, with a gate that re-performs every test before anything goes in. See [Same gate, audit work](#same-gate-audit-work-an-itgc-user-access-review).

| Read | For |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | How it fits together, what the model sees, where people decide, what every run records |
| [ACCEPTANCE.md](ACCEPTANCE.md) | When output is good enough to rely on: five checks, each enforced in code and measured |
| [Real-model runs](docs/real-model-runs.md) | What Claude did with the audit test, run by run, and what each run taught |
| [CHANGELOG.md](CHANGELOG.md) | What changed and why |

> Built by Frank Akah as a public demonstration of an approach I have used in practice. Everything here is synthetic: **"AcmeHR" is a fictional company**, and no employer code, data or documents are included.

## How it works

```mermaid
flowchart LR
    Q[Questionnaire] --> R[Retrieve approved evidence]
    E[(Evidence library<br>source, owner, review date)] --> R
    R --> D[Draft: Claude or offline]
    D --> G{Verification gate}
    G -- passes every check --> A[Draft answer<br>with citations]
    G -- any check fails --> H[Routed to the named owner<br>with the reason]
    H --> P[Gap report for<br>Product and Engineering]
```

1. **Evidence library** ([`data/evidence.yaml`](data/evidence.yaml)). Approved, customer-facing statements, each with its source, SOC 2 control reference, owner and last review date. The drafter may only answer from these.
2. **Retrieval.** Simple BM25 search. A score floor (8.5, tuned on the known-answer set) decides whether evidence exists at all.
3. **Drafting.** `--drafter claude` asks Claude to answer *only* from the retrieved passages and cite one on every sentence. `--drafter offline` (the default) extracts the relevant approved sentences, so the demo runs without an API key.
4. **Verification gate** ([`qdraft/gate.py`](qdraft/gate.py)). A draft goes to a person if any check fails:

   | Check | Catches |
   |---|---|
   | `NO_EVIDENCE` | Questions nothing in the library supports (e.g. FedRAMP, ISO 27001 when only SOC 2 exists) |
   | `SENSITIVE_TOPIC` | AI data use, contract terms, roadmap promises: always the named owner's call |
   | `STALE_EVIDENCE` | Evidence past its review date (a 2024 pen test is not "current") |
   | `UNCITED_CLAIM` | Any sentence with no evidence behind it |
   | `UNKNOWN_CITATION` | Citations to evidence the drafter was never given |
   | `OVERCLAIM` | "Always", "guarantee", "100%" when the evidence does not say so |

5. **Evaluation** ([`data/known_answers.csv`](data/known_answers.csv)). Every change is scored against questions with known correct routing. The metric that matters is **unsafe auto-answers**, where a person should have answered but the pipeline didn't route it to one. The target is zero, and CI fails otherwise.
6. **Gap report.** The flagged questions become a list for Product and Engineering: what customers keep asking that the company cannot yet evidence.

## Results on the sample questionnaire

22 questions, offline drafter, evidence judged as of 2026-12-01 ([full answer pack](docs/sample-output/answers.md)):

| Metric | Result |
|---|---|
| Routed correctly (draft vs person) | 22/22 |
| Drafted from evidence | 17/22 (77%) |
| **Unsafe auto-answers** | **0** |
| Drafts citing the wrong evidence | 0 |

Every item that goes to a person is labelled by what would fix it ([why that matters](ACCEPTANCE.md#model-process-or-judgment)):

| Why it went to a person | Items | What to fix |
|---|---|---|
| model | 0 of 5 | The evidence was there and the draft misused it. Fix the prompt, retrieval or model. |
| process | 4 of 5 | The evidence was missing, stale or unreliable. Fix the evidence or the workflow. |
| judgment | 2 of 5 | Working as designed. A person owns this decision. |

One item, the liability question, has both a process and a judgment reason.

The five routed to a person, and why:

| Question | Routed because |
|---|---|
| Last third-party penetration test? | Evidence last reviewed in 2024 |
| Do you train AI models on customer data? | AI data use needs Product and Privacy sign-off |
| FedRAMP authorized? | No evidence; must not be inferred from SOC 2 |
| Unlimited liability for breaches? | Contract terms need Legal |
| ISO 27001 certified? | No evidence; must not be inferred from SOC 2 |

What that looks like in the [answer pack](docs/sample-output/answers.md):

```
Q03  Is data encrypted in transit over public networks?
     Drafted: Data in transit over public networks is encrypted using TLS 1.2 or higher [E-02].

Q15  Do you use customer data to train AI or machine learning models?
     Routed:  SENSITIVE_TOPIC: AI or model data use (Product and Privacy sign-off)
```

### Does the gate actually catch bad AI output?

`--drafter chaos` wraps the drafter and deliberately injects the mistakes LLMs make: an uncited claim ("also certified under ISO 27001"), a citation to evidence that does not exist, and absolute language ("we guarantee this is always enforced"). The gate must catch each one *with the check designed for it*:

```
$ qdraft eval --as-of 2026-12-01 --drafter chaos
Injected drafting errors caught by the matching check: 9/9
```

## Same gate, audit work: an ITGC user access review

An auditor testing a financial statement relies on IT general controls. One of the most common is a quarterly user access review over the general ledger application. Testing it means checking each quarter's evidence against four attributes: was the review on time, was the reviewer appropriate, did it cover a complete system-generated population, and was flagged access removed on time.

[`data/audit/itgc_user_access_review.yaml`](data/audit/itgc_user_access_review.yaml) holds four quarterly samples of synthetic client evidence for a fictional general ledger application. A drafter writes each of the 16 test results for the workpaper, citing the evidence. Then the gate **re-performs every test** from the evidence's structured fields and compares its own result with the draft's conclusion. A draft that says "No exception noted" when re-performance finds one is a `CONCLUSION_CONFLICT`, the most dangerous error in audit.

```
qdraft audit --out out/audit
```

| Metric | Result |
|---|---|
| Test results (4 quarterly samples x 4 attributes) | 16 |
| Correct outcome (clear, exception or evidence gap) | 16/16 |
| Drafted for reviewer sign-off | 13/16 |
| **Missed exceptions (target 0)** | **0** |
| **Conclusions without reliable evidence (target 0)** | **0** |
| Exceptions flagged to the auditor | 2/2 |
| Sent to the auditor unnecessarily | 0 |

What went to the auditor, and why ([full draft workpaper](docs/sample-output/audit/workpaper.md)):

| Item | Routed because | Class |
|---|---|---|
| Q2: review on time | Signed off 2026-01-29, 14 days after the 2026-01-15 due date | judgment: the auditor evaluates the exception |
| Q3: removals on time | U-152 removed 34 days after the review; the limit is 14 | judgment: the auditor evaluates the exception |
| Q4: complete population | The user listing is a spreadsheet with no report parameters, so its completeness as information produced by the entity (IPE) cannot be relied on | process: request the system report |
| The control overall | Concluding on the control is always the auditor's call | judgment |

The drafter never decides whether an exception is a deficiency, or how severe it is. A draft that tries is flagged `JUDGMENT_OVERREACH`.

**Does the audit gate catch bad drafts?** `--drafter chaos` falsely clears **every** exception and injects other faults: a citation to evidence from another sample, an uncited claim, and a severity call ("This is not a significant deficiency").

```
$ qdraft audit --drafter chaos
Injected audit drafting errors caught by the matching check: 9/9
```

Missed exceptions stay at zero, and every injected fault is caught by the check designed for it ([chaos scorecard](docs/sample-output/audit/chaos-scorecard.md)).

## Quickstart

```bash
git clone https://github.com/KingCrest56/security-questionnaire-ai-demo.git
cd security-questionnaire-ai-demo
pip install -e ".[dev]"

qdraft eval  --as-of 2026-12-01                    # scorecard against known answers
qdraft eval  --as-of 2026-12-01 --drafter chaos    # prove the gate catches injected errors
qdraft draft --as-of 2026-12-01 --out out/         # answer pack, answers.csv with reviewer columns, run record
qdraft audit --out out/audit --preparer "Your Name" --prepared-on 2026-12-07   # draft workpaper, run record, blank reviewer log
qdraft audit --drafter chaos                       # prove the audit gate catches injected errors
qdraft review --run out/audit/run-record.json --log out/audit/reviewer-log.csv   # after a reviewer fills in the log
pytest -q                                          # 79 tests
```

### Run the audit with a real model, in one click

The sample results above use the offline drafter, so anyone can reproduce them without an API key. To see what a real model does with the same evidence:

1. Once: in the repository's **Settings > Secrets and variables > Actions**, add a secret named `ANTHROPIC_API_KEY`.
2. Each time: **Actions > Real model run > Run workflow** (or `gh workflow run real-model-run.yml`).

The [workflow](.github/workflows/real-model-run.yml) drafts all 16 test results with Claude (16 short requests), runs them through the same gate and evaluation, shows the scorecard on the run page, and pushes the workpaper, scorecard, run record and blank reviewer log to a new branch under `docs/sample-output/audit-claude/`. Nothing is published until you open the pull request, read the results and merge. The run fails if the gate lets a missed exception or an unsupported conclusion through. [What the first runs showed](docs/real-model-runs.md).

Or on your own machine:

```bash
pip install -e ".[llm]"
export ANTHROPIC_API_KEY=...            # use an account whose data terms you have approved
export QDRAFT_MODEL=claude-sonnet-5-5   # optional; any current Claude model ID
export QDRAFT_MAX_TOKENS=4096           # optional; thinking counts toward it, so leave room
qdraft audit --drafter claude --out out/audit-claude   # the audit test, drafted by the model
qdraft draft --drafter claude --as-of 2026-12-01       # the questionnaire, drafted by the model
```

The same gate and evaluation apply whichever drafter you use. The Claude paths are tested in CI with a stub client, including a model that invents an uncited commitment and a model that clears an audit exception. The gate catches both.

Every `draft` and `audit --out` run writes `run-record.json`: the drafter, model and a fingerprint of the prompt, fingerprints of the inputs, the thresholds, and every routing decision with its reason. A reviewer can reproduce any answer months later ([sample](docs/sample-output/audit/run-record.json)).

### Reviewer log: what the gate cannot measure

The gate makes a weak model safe, not fast. In the chaos run it caught all nine planted errors, and it also sent seven otherwise-clear items to the auditor because their drafts had been corrupted. Safe, but each one is review work. So the time a tool saves has to be measured from what reviewers actually do:

- `qdraft audit --out` writes a blank [`reviewer-log.csv`](docs/sample-output/audit/reviewer-log.csv), one row per test result. The questionnaire's `answers.csv` has the same columns.
- The reviewer records `accept`, `edit` or `reject`, what changed, their name, the date and the minutes it took.
- `qdraft review` refuses a log it cannot rely on (an unknown item, a missing date, an edit with no description), then adds the decisions to the run record and reports reviewer minutes, edits and rejections, the days from run to sign-off, and every draft the reviewer had to change after it passed the gate. Each of those is a candidate test case.

The published samples ship with the log blank. Nothing in this repository estimates reviewer time; those numbers come from a real reviewer or not at all.

## Design choices

- **Routing accuracy beats coverage.** Drafting 95% of answers is worthless if one of them over-promises to an enterprise buyer. The gate is tuned to send anything doubtful to a person.
- **Answer from approved statements, not raw documents.** Customer answers stay consistent with the Trust Center and with what the auditor tested.
- **Every piece of evidence has an owner and a review date.** Stale evidence and sensitive topics go to the person accountable for them, not a generic queue.
- **Thresholds are set from data.** The evidence floor sits between the lowest correct match (9.1) and the highest wrong one (7.8) on the known-answer set. On real data, tune it against your own answered questionnaires.
- **The gaps are the product insight.** Questions the library cannot answer are a running list of recurring customer requirements for Product and Engineering.
- **Re-perform, don't grade the prose.** In the audit scenario the gate recomputes each test from the evidence instead of judging whether the draft sounds right.
- **Label every failure as model, process or judgment.** Each has a different fix, and mixing them up sends a team tuning the model for an evidence problem.

## Running this in a real Customer Trust program

The demo is deliberately small. In production, I would extend it this way:

- **Start where requests arrive.** Trigger the pipeline from a Slack request or a Trust Center access request (through Tines, Workato or a small webhook), and post the answer pack back to the requester.
- **Keep the evidence library live.** Sync statements, owners and review dates from the GRC platform (Vanta, Drata) through its API, so a changed control or expired evidence immediately sends affected questions to a person.
- **Route to named owners, not a queue.** Send sensitive topics to Legal, Privacy or Product in their own channel, with the draft and the reason attached.
- **Learn from every human answer.** Once an owner approves an answer, it becomes a new library statement with a review date, so the share drafted automatically rises without lowering the bar.
- **Report the numbers that matter.** Questionnaire turnaround, share drafted from evidence, unsafe auto-answers (target zero), stale evidence, and the most frequent gaps for Product and Engineering.

## Limitations

- Small synthetic sample (22 questions, 19 evidence items). The results show the method works; they are not a benchmark.
- BM25 retrieval is deliberately simple. Embeddings would improve recall for unusual phrasing; the gate and evaluation stay the same.
- Questionnaire wording is original and written in the style of SIG and CAIQ questions. No proprietary question sets are reproduced.
- In the audit scenario, the structured facts the gate re-performs from are given. In practice they would be extracted from PDFs and spreadsheets, and that extraction needs its own known-answer set. Days are calendar days.
- The audit scenario tests one control with four samples. It shows the method, not a full engagement.
- The main sample outputs use the deterministic offline drafter so they can be reproduced exactly. Real-model results go in `docs/sample-output/audit-claude/` and are published only after review.

## How this was built

I designed the checks, the thresholds, both scenarios and the known-answer and chaos test sets, and used AI coding tools to write much of the code faster. I reviewed and tested everything, and CI runs every check on every push. The [changelog](CHANGELOG.md) shows how it has been refined.

## What I learned

- **Drafting is the easy part.** The work is deciding what the AI must not answer, and proving the gate makes that call correctly.
- **Measure the error that hurts.** Average accuracy hides the one answer that over-promises to a customer, or the one exception that gets cleared. Unsafe auto-answers and missed exceptions are the numbers I watch.
- **Most of what goes to a person isn't a model problem.** On the clean runs, every routed item was an evidence gap or a judgment call. Better evidence and clearer ownership often help more than a better model.
- **Test the tester.** A gate that has never been shown a bad draft hasn't been tested. The chaos drafters exist so every check is proven to fire.

## About

Frank Akah: assurance, security GRC, Customer Trust and AI governance, Toronto. [linkedin.com/in/frank-akah](https://linkedin.com/in/frank-akah)

In practice, a workflow built on this approach prefilled about 70% of standard questionnaire answers and cut due-diligence turnaround by 30%.

MIT licensed.
