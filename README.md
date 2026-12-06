# qdraft: AI drafting for security questionnaires, with a gate that knows when to stop

[![ci](https://github.com/KingCrest56/security-questionnaire-ai-demo/actions/workflows/ci.yml/badge.svg)](https://github.com/KingCrest56/security-questionnaire-ai-demo/actions/workflows/ci.yml)

**AI drafts, evidence decides, and a person signs off.**

Customer security questionnaires repeat. Most answers already exist in a company's SOC 2 evidence, policies and Trust Center, yet every new questionnaire still lands on someone's desk. Using an LLM to draft answers is the obvious fix. The risk is just as obvious: a confident, fluent answer that commits the company to something it cannot prove.

This repository shows how I approach that problem. Drafting is the easy part. The value is in the **verification gate**, which decides which questions a person must answer, and in the **evaluation loop**, which proves the gate works before anyone relies on it.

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

## Quickstart

```bash
git clone https://github.com/KingCrest56/security-questionnaire-ai-demo.git
cd security-questionnaire-ai-demo
pip install -e ".[dev]"

qdraft eval  --as-of 2026-12-01                    # scorecard against known answers
qdraft eval  --as-of 2026-12-01 --drafter chaos    # prove the gate catches injected errors
qdraft draft --as-of 2026-12-01 --out out/         # answer pack: out/answers.md and out/answers.csv
pytest -q                                          # 22 tests
```

With Claude as the drafter:

```bash
pip install -e ".[llm]"
export ANTHROPIC_API_KEY=...            # use an account whose data terms you have approved
export QDRAFT_MODEL=claude-sonnet-5-5   # optional; any current Claude model ID
qdraft draft --drafter claude --as-of 2026-12-01
```

The same gate and evaluation apply whichever drafter you use. The Claude path is tested in CI with a stub client, including a case where the model invents an uncited commitment and the gate catches it.

## Design choices

- **Routing accuracy beats coverage.** Drafting 95% of answers is worthless if one of them over-promises to an enterprise buyer. The gate is tuned to send anything doubtful to a person.
- **Answer from approved statements, not raw documents.** Customer answers stay consistent with the Trust Center and with what the auditor tested.
- **Every piece of evidence has an owner and a review date.** Stale evidence and sensitive topics go to the person accountable for them, not a generic queue.
- **Thresholds are set from data.** The evidence floor sits between the lowest correct match (9.1) and the highest wrong one (7.8) on the known-answer set. On real data, tune it against your own answered questionnaires.
- **The gaps are the product insight.** Questions the library cannot answer are a running list of recurring customer requirements for Product and Engineering.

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

## About

Frank Akah: security GRC, Customer Trust and AI governance, Toronto. [linkedin.com/in/frank-akah](https://linkedin.com/in/frank-akah)

In practice, a workflow built on this approach prefilled about 70% of standard questionnaire answers and cut due-diligence turnaround by 30%.

MIT licensed.
