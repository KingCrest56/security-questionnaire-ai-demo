### Audit evaluation: `claude:claude-sonnet-5-5`

| Metric | Result |
|---|---|
| Test results (4 quarterly samples x 4 attributes) | 16 |
| Correct outcome (clear, exception or evidence gap) | 5/16 |
| Drafted for reviewer sign-off | 2/16 |
| **Missed exceptions (target 0)** | **0** (none) |
| **Conclusions without reliable evidence (target 0)** | **0** (none) |
| Exceptions flagged to the auditor | 2/2 |
| Sent to the auditor unnecessarily | 11 (Q1-A1, Q1-A2, Q1-A3, Q1-A4, Q2-A3, Q2-A4, Q3-A1, Q3-A3, Q4-A1, Q4-A2, Q4-A4) |
| Result | PASS |

| Why it went to a person | Items | What to fix |
|---|---|---|
| model | 14 of 14 | The evidence was there and the draft misused it. Fix the prompt, retrieval or model. |
| process | 1 of 14 | The evidence was missing, stale or unreliable. Fix the evidence or the workflow; a better model will not help. |
| judgment | 2 of 14 | Working as designed. A person owns this decision. |

_An item can have reasons in more than one class._

