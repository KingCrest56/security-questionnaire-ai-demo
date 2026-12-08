# Architecture

qdraft applies one pattern to two kinds of work: **draft, verify, route, record**.

- **Security questionnaires.** Draft customer answers from an approved evidence library.
- **Audit test results.** Draft the result of each test of an IT general control (a quarterly user access review) from the client's evidence, for the workpaper.

In both, the AI only drafts. A verification gate decides what a person must handle, and every run leaves a record a reviewer can follow later.

## The pattern

```mermaid
flowchart LR
    subgraph EV[Evidence]
        E1[(Approved statements<br>source, owner, review date)]
        E2[(Client evidence per sample<br>text + structured facts)]
    end
    subgraph DR[Drafting]
        R[Retrieve or select<br>the evidence for this item]
        D[Drafter<br>offline, Claude or chaos]
    end
    subgraph GT[Verification gate]
        C1[Citation checks]
        C2[Evidence checks<br>missing, stale, unreliable]
        C3[Re-performance<br>audit only]
        C4[Judgment rules<br>sensitive topics, exceptions, severity]
    end
    E1 --> R
    E2 --> R
    R --> D --> C1 --> C2 --> C3 --> C4
    C4 -- every check passes --> OK[Draft for reviewer sign-off]
    C4 -- any check fails --> P[Routed to a person<br>reason + model, process or judgment]
    OK --> REC[Answer pack or workpaper<br>+ run record]
    P --> REC
    P --> GAP[Gap report for<br>Product and Engineering]
```

Nothing the model writes reaches a customer or a workpaper directly. Its draft is an input to the gate.

## Components

| Module | Responsibility |
|---|---|
| [`qdraft/models.py`](qdraft/models.py) | Loads the evidence library, questionnaire and known answers |
| [`qdraft/retrieve.py`](qdraft/retrieve.py) | BM25 retrieval over approved statements, with a score floor set from data |
| [`qdraft/draft.py`](qdraft/draft.py) | Questionnaire drafters: offline (extractive), Claude (constrained prompt), chaos (fault injection) |
| [`qdraft/gate.py`](qdraft/gate.py) | Questionnaire gate: citations, staleness, sensitive topics, overclaims |
| [`qdraft/audit.py`](qdraft/audit.py) | Audit scenario: engagement data, re-performance of each attribute, the audit gate, scoring |
| [`qdraft/audit_draft.py`](qdraft/audit_draft.py) | Audit drafters: offline, Claude, and chaos that falsely clears exceptions |
| [`qdraft/taxonomy.py`](qdraft/taxonomy.py) | Classifies every gate reason as model, process or judgment |
| [`qdraft/runlog.py`](qdraft/runlog.py) | Run record: drafter, model, prompt fingerprint, input fingerprints, thresholds, every decision |
| [`qdraft/evaluate.py`](qdraft/evaluate.py), [`qdraft/report.py`](qdraft/report.py) | Scorecards, answer pack, draft workpaper |
| [`qdraft/cli.py`](qdraft/cli.py) | `qdraft draft`, `qdraft eval`, `qdraft audit` |

## What the model sees, and what it never sees

| The model sees | The model never sees |
|---|---|
| The system prompt with its rules (cite every sentence, use only the passages, never judge severity) | The gate's checks, thresholds or re-performance logic |
| The question, or the control, sample and test rule | The structured facts the gate re-performs from |
| Only the retrieved passages, or only this sample's evidence | Other samples' evidence, the known answers, the evaluation results |

The API key comes from the environment. The README asks you to use an account whose data terms you have approved, because evidence passages leave the machine when the Claude drafter runs.

## Where people decide

| Decision | Who | How the gate routes it |
|---|---|---|
| A commitment on AI data use, contract terms or the roadmap | The named owner (Product, Privacy, Legal) | `SENSITIVE_TOPIC` |
| Whether an audit exception is a deficiency, and how severe | The auditor | `EXCEPTION_FOUND`; a draft that tries is flagged `JUDGMENT_OVERREACH` |
| What to request when the client's evidence cannot be relied on | The auditor | `MISSING_EVIDENCE` |
| The overall conclusion on the control | The auditor | Always routed as `JUDGMENT_CALL` |
| Accepting, editing or rejecting a draft that passed the gate | The reviewer | Reviewer columns in `answers.csv` or `reviewer-log.csv`, read back by `qdraft review` |

## What every run records

`qdraft draft --out` and `qdraft audit --out` write `run-record.json`:

- the drafter, model and a fingerprint of the system prompt, so a prompt change is visible;
- fingerprints of the evidence and question or engagement files;
- the thresholds and rules the gate applied;
- every item's route, reasons, failure class, citations and draft.

That is enough to reproduce a run, compare two runs after a model or prompt change, and answer "why did this go into the file?" months later. See the [sample run record](docs/sample-output/audit/run-record.json).

After review, `qdraft review` adds what the reviewer did to the same record: each item's decision (accept, edit or reject), what changed, who, when and how many minutes, plus a summary of reviewer workload and every draft that needed changing after it passed the gate. The gate measures safety; the reviewer log measures whether the tool saves time.

## How it is tested

- **Unit tests** for each check, each re-performance rule and the run record.
- **Known-answer evaluation.** Questionnaire: unsafe auto-answers must be zero. Audit: missed exceptions and conclusions without reliable evidence must be zero.
- **Chaos evaluation.** Faults are injected on purpose, and each must be caught by the check designed for it, not by luck.
- **CI** runs all of it on every push and fails the build on any unsafe answer or missed exception. The real-model path is tested with a stub client, so CI needs no API key.
- **Real-model runs** are triggered by hand ([workflow](.github/workflows/real-model-run.yml)) and land on a branch for review, so a model's output is read before it is published.

## Production path (proposed, not built here)

- **Extraction with its own checks.** In the audit scenario the structured facts are given. In practice they would be extracted from PDFs and spreadsheets, and that step needs its own known-answer set before the gate can rely on it.
- **Retrieval at scale.** Embeddings instead of BM25 for unusual phrasing. The gate and evaluation stay the same.
- **A reviewer step inside the engagement.** A draft enters the file only after a person accepts, edits or rejects it, and that decision is captured. The reviewer log here is the file-based version of that step.
- **Learning from reviewers.** Accepted answers become new approved statements. Edits and rejections become new known-answer cases.
- **Drift checks.** Re-run the evaluations whenever the model, the prompt fingerprint or the evidence changes, and compare run records.
