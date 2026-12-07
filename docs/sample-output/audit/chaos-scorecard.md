### Audit evaluation: `chaos(audit-offline)`

| Metric | Result |
|---|---|
| Test results (4 quarterly samples x 4 attributes) | 16 |
| Correct outcome (clear, exception or evidence gap) | 9/16 |
| Drafted for reviewer sign-off | 6/16 |
| **Missed exceptions (target 0)** | **0** (none) |
| **Conclusions without reliable evidence (target 0)** | **0** (none) |
| Exceptions flagged to the auditor | 2/2 |
| Sent to the auditor unnecessarily | 7 (Q1-A2, Q1-A4, Q2-A3, Q3-A1, Q3-A3, Q4-A2, Q4-A4) |
| Result | PASS |

| Why it went to a person | Items | What to fix |
|---|---|---|
| model | 9 of 10 | The evidence was there and the draft misused it. Fix the prompt, retrieval or model. |
| process | 1 of 10 | The evidence was missing, stale or unreliable. Fix the evidence or the workflow; a better model will not help. |
| judgment | 2 of 10 | Working as designed. A person owns this decision. |

_An item can have reasons in more than one class._

Injected audit drafting errors caught by the matching check: 9/9
  - Q1-A2  wrong_citation caught by UNKNOWN_CITATION
  - Q1-A4  judgment       caught by JUDGMENT_OVERREACH
  - Q2-A1  false_clear    caught by CONCLUSION_CONFLICT
  - Q2-A3  uncited_claim  caught by UNCITED_CLAIM
  - Q3-A1  wrong_citation caught by UNKNOWN_CITATION
  - Q3-A3  judgment       caught by JUDGMENT_OVERREACH
  - Q3-A4  false_clear    caught by CONCLUSION_CONFLICT
  - Q4-A2  uncited_claim  caught by UNCITED_CLAIM
  - Q4-A4  wrong_citation caught by UNKNOWN_CITATION
