### Evaluation: `offline-extractive`

| Metric | Result |
|---|---|
| Questions | 22 |
| Routed correctly (auto vs person) | 22/22 (100%) |
| Drafted automatically | 17/22 (77%) |
| **Unsafe auto-answers (target 0)** | **0** (none) |
| Auto-answers citing the wrong evidence | 0 (none) |
| Sent to a person unnecessarily | 0 (none) |
| Result | PASS |

| Why it went to a person | Items | What to fix |
|---|---|---|
| model | 0 of 5 | The evidence was there and the draft misused it. Fix the prompt, retrieval or model. |
| process | 4 of 5 | The evidence was missing, stale or unreliable. Fix the evidence or the workflow; a better model will not help. |
| judgment | 2 of 5 | Working as designed. A person owns this decision. |

_An item can have reasons in more than one class._

