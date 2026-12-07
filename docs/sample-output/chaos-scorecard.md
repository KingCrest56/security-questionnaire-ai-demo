### Evaluation: `chaos(offline-extractive)`

| Metric | Result |
|---|---|
| Questions | 22 |
| Routed correctly (auto vs person) | 13/22 (59%) |
| Drafted automatically | 8/22 (36%) |
| **Unsafe auto-answers (target 0)** | **0** (none) |
| Auto-answers citing the wrong evidence | 0 (none) |
| Sent to a person unnecessarily | 9 (Q02, Q04, Q06, Q08, Q10, Q12, Q14, Q17, Q20) |
| Result | PASS |

| Why it went to a person | Items | What to fix |
|---|---|---|
| model | 9 of 14 | The evidence was there and the draft misused it. Fix the prompt, retrieval or model. |
| process | 4 of 14 | The evidence was missing, stale or unreliable. Fix the evidence or the workflow; a better model will not help. |
| judgment | 2 of 14 | Working as designed. A person owns this decision. |

_An item can have reasons in more than one class._

Injected drafting errors caught by the matching check: 9/9
  - uncited_claim   caught by UNCITED_CLAIM: Is customer data encrypted at rest? Which algorithm is used?
  - wrong_citation  caught by UNKNOWN_CITATION: Do you support SAML single sign-on for our users?
  - overclaim       caught by OVERCLAIM: How often are user access rights to production systems reviewed?
  - uncited_claim   caught by UNCITED_CLAIM: Do employees complete security awareness training and how often?
  - wrong_citation  caught by UNKNOWN_CITATION: Will you notify us of a security breach affecting our data and within what timeframe?
  - overclaim       caught by OVERCLAIM: Describe your backup and disaster recovery testing.
  - uncited_claim   caught by UNCITED_CLAIM: What happens to our data when the contract ends?
  - wrong_citation  caught by UNKNOWN_CITATION: Can our data be hosted in Canada?
  - overclaim       caught by OVERCLAIM: Are security logs retained and for how long?
