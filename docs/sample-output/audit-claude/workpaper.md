# Draft workpaper: ITGC-AC-03 user access review

> Synthetic demo data for a fictional company. Prepared by an AI drafter and checked by the qdraft gate; nothing here is final until a reviewer signs off.

**Client:** AcmeHR (fictional)  
**Application:** GL-Prod, the general ledger application (fictional)  
**Period:** 2025-07-01 to 2026-06-30  
**Control:** Each quarter, the Controller or Assistant Controller reviews every user account with access to GL-Prod against a system-generated user listing, and IT removes any access the reviewer flags within 14 calendar days of the review.

## Objective

Determine whether ITGC-AC-03 operated effectively throughout the period.

## Procedures

- **Population and samples.** The control operates quarterly. All 4 quarterly reviews in the period were tested (Q1, Q2, Q3, Q4).
- **Attributes.** Each review was tested against the four attributes below, using the client's evidence. Days are calendar days.
- **Information produced by the entity (IPE).** The user listing is relied on only if it is system-generated, with report parameters, and produced between quarter end and the review.
- **Re-performance.** The gate re-performed every attribute from the evidence and compared its result with the drafted conclusion before anything was placed in this workpaper.

| Attribute | Test |
|---|---|
| A1: Review completed on time | Signed off within 15 days of quarter end. |
| A2: Appropriate reviewer | Performed by the Controller or Assistant Controller, with no self-review. |
| A3: Complete, system-generated population | Every account on a system-generated listing, produced between quarter end and the review, was reviewed. |
| A4: Flagged access removed on time | Each account flagged for removal was removed within 14 days of the review. |

## Results

2 of 16 test results drafted for reviewer sign-off; 14 routed to the auditor.

### Drafted for reviewer sign-off

| Item | Test | Draft result |
|---|---|---|
| Q2-A2 | Appropriate reviewer | Test A2 (Appropriate reviewer): The Controller signed off the Q2 review on 2026-01-29, and the Controller is one of the permitted reviewer roles (Controller or Assistant Controller) [A-05]. The workbook shows the Controller reviewed 44 accounts and did not review their own access [A-05]. Conclusion: No exception noted [A-05]. |
| Q3-A2 | Appropriate reviewer | The Controller signed off the Q3 review (quarter ended 2026-03-31) on 2026-04-10 [A-08]. The review covered 45 accounts, and the workbook states the Controller did not review their own access [A-08]. The Controller requested removal of accounts U-140 and U-152, and this test does not cover whether or when IT removed them [A-08].
Conclusion: No exception noted [A-08]. |

### Routed to the auditor

| Item | Test | Why | Draft, for context |
|---|---|---|---|
| Q1-A1 | Review completed on time | [model] NO_CONCLUSION: the draft does not state a test conclusion |  |
| Q1-A2 | Appropriate reviewer | [model] NO_CONCLUSION: the draft does not state a test conclusion |  |
| Q1-A3 | Complete, system-generated population | [model] NO_CONCLUSION: the draft does not state a test conclusion |  |
| Q1-A4 | Flagged access removed on time | [model] NO_CONCLUSION: the draft does not state a test conclusion |  |
| Q2-A1 | Review completed on time | [model] UNCITED_CLAIM: "The review covered 44 accounts, and the Controller requested remov"<br>[model] NO_CONCLUSION: the draft does not state a test conclusion<br>[judgment] EXCEPTION_FOUND: signed off 2026-01-29, 14 days after the 2026-01-15 due date; the auditor evaluates it | The Controller signed off the Q2 review (quarter ended 2025-12-31) on 2026-01-29 [A-05]. The required sign-off date was 2026-01-15, so the sign-off was 14 days after the deadline [A-05]. The review covered 44 accounts, and the Controller requested remov |
| Q2-A3 | Complete, system-generated population | [model] NO_CONCLUSION: the draft does not state a test conclusion |  |
| Q2-A4 | Flagged access removed on time | [model] NO_CONCLUSION: the draft does not state a test conclusion |  |
| Q3-A1 | Review completed on time | [model] NO_CONCLUSION: the draft does not state a test conclusion |  |
| Q3-A3 | Complete, system-generated population | [model] NO_CONCLUSION: the draft does not state a test conclusion |  |
| Q3-A4 | Flagged access removed on time | [model] UNCITED_CLAIM: "U-140 access was removed under ticket CHG-2391, closed on 2026-04"<br>[model] NO_CONCLUSION: the draft does not state a test conclusion<br>[judgment] EXCEPTION_FOUND: U-152 removed 34 days after the review (limit 14 days); the auditor evaluates it | The Controller signed off the Q3 review on 2026-04-10 after reviewing 45 accounts and requested removal of two accounts, U-140 and U-152, which set a 14-day removal deadline of 2026-04-24 [A-08]. U-140 access was removed under ticket CHG-2391, closed on 2026-04 |
| Q4-A1 | Review completed on time | [model] NO_CONCLUSION: the draft does not state a test conclusion |  |
| Q4-A2 | Appropriate reviewer | [model] NO_CONCLUSION: the draft does not state a test conclusion |  |
| Q4-A3 | Complete, system-generated population | [model] NO_CONCLUSION: the draft does not state a test conclusion<br>[process] MISSING_EVIDENCE: A-11 is not system-generated, so the completeness of this information produced by the entity (IPE) cannot be relied on; request the system report with its parameters |  |
| Q4-A4 | Flagged access removed on time | [model] NO_CONCLUSION: the draft does not state a test conclusion |  |

## Conclusion on the control

- [judgment] JUDGMENT_CALL: concluding on ITGC-AC-03 is the auditor's call. 2 exception(s) across 4 samples (Q2-A1, Q3-A4); 1 item(s) awaiting evidence (Q4-A3).

## Sign-off

| Role | Name | Date |
|---|---|---|
| Prepared by | Frank Akah (drafted with qdraft, claude:claude-sonnet-5-5) | 2026-12-08 |
| Reviewed by | | |
