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

5 of 16 test results drafted for reviewer sign-off; 11 routed to the auditor.

### Drafted for reviewer sign-off

| Item | Test | Draft result |
|---|---|---|
| Q1-A3 | Complete, system-generated population | The GL_USER_ACCESS report, run on 2025-10-01 (after the 2025-09-30 quarter end and before the review), listed 42 active GL-Prod user accounts [A-01]. The Controller signed off the Q1 review on 2025-10-09, and the signed workbook covers 42 accounts [A-02]. The Controller reviewed 41 of those accounts, the CFO reviewed the Controller's own account, and the Controller requested removal of account U-118, with no removal date in this passage [A-02].
Conclusion: No exception noted [A-02]. |
| Q1-A4 | Flagged access removed on time | The Controller signed off the Q1 review (quarter ended 2025-09-30) on 2025-10-09; the workbook covers 42 accounts, of which the Controller reviewed 41 and the CFO reviewed the Controller's own account [A-02]. The Controller flagged one account, U-118, for removal [A-02]. IT ticket CHG-2207 removed GL-Prod access for U-118 and was closed on 2025-10-14, 5 calendar days after the review sign-off and within the 14-day requirement [A-02][A-03].
Conclusion: No exception noted [A-03]. |
| Q2-A3 | Complete, system-generated population | The GL_USER_ACCESS report was run on 2026-01-05, after the 2025-12-31 quarter end and before the review sign-off, and it lists 44 active GL-Prod user accounts [A-04]. The Controller signed off the Q2 review on 2026-01-29, and the signed workbook covers 44 accounts, which agrees to the count on the system-generated listing [A-05]. The Controller reviewed 43 of the accounts, the CFO reviewed the Controller's own account, and the Controller requested removal of account U-131 [A-05].

Conclusion: No exception noted [A-05]. |
| Q3-A3 | Complete, system-generated population | The GL_USER_ACCESS report, run on 2026-04-02 with its parameters shown, which falls after the 2026-03-31 quarter end and before the review, listed 45 active GL-Prod accounts [A-07]. The Controller signed off the Q3 review workbook on 2026-04-10, and it covers 45 accounts, the same count as the listing [A-08]. The Controller reviewed 44 of those accounts and the CFO reviewed the Controller's own account, so that one account was not reviewed by the Controller or Assistant Controller, which is left for the auditor to evaluate [A-08]. Conclusion: No exception noted [A-08]. |
| Q4-A1 | Review completed on time | The Assistant Controller signed off the Q4 review on 2026-07-08, 7 days before the 2026-07-15 deadline [A-12]. The signed workbook covers 46 accounts, of which the Assistant Controller reviewed 45 and the CFO reviewed the Assistant Controller's own account [A-12]. The Assistant Controller requested no removals [A-12].

Conclusion: No exception noted [A-12]. |

### Routed to the auditor

| Item | Test | Why | Draft, for context |
|---|---|---|---|
| Q1-A1 | Review completed on time | [model] UNCITED_CLAIM: "The signed workbook covers 42 accounts." | Test A1 result: The Controller signed off the Q1 review on 2025-10-09, before the 2025-10-15 deadline for the quarter ended 2025-09-30 [A-02]. The signed workbook covers 42 accounts. The Controller reviewed 41 of them, and the CFO reviewed the Controller's own account [A-02]. The Controller requested removal of account U-118, but the passage gives no removal date, so removal timing is not addressed by this test [A-02].

Conclusion: No exception noted [A-02]. |
| Q1-A2 | Appropriate reviewer | [model] CONCLUSION_CONFLICT: draft says 'Exception noted', but re-performance shows 'No exception noted' (reviewed by the Controller, with the Controller's own access reviewed by the CFO) | The Controller signed off the Q1 review (quarter ended 2025-09-30) on 2025-10-09, and the signed workbook covers 42 accounts. [A-02] The Controller reviewed 41 of the 42 accounts, and the Controller's own account was not among them. [A-02] The Controller's own account was reviewed by the CFO, who is not one of the permitted reviewer roles (Controller or Assistant Controller). [A-02]
Conclusion: Exception noted [A-02]. |
| Q2-A1 | Review completed on time | [judgment] EXCEPTION_FOUND: signed off 2026-01-29, 14 days after the 2026-01-15 due date; the auditor evaluates it | The Q2 review for the quarter ended 2025-12-31 had a sign-off deadline of 2026-01-15, and the Controller signed it off on 2026-01-29, which is 14 days after that deadline [A-05]. The signed workbook covers 44 accounts, of which the Controller reviewed 43 and the CFO reviewed the Controller's own account [A-05]. The Controller requested removal of account U-131, and the passage gives no removal date [A-05]. Conclusion: Exception noted [A-05]. |
| Q2-A2 | Appropriate reviewer | [model] CONCLUSION_CONFLICT: draft says 'Exception noted', but re-performance shows 'No exception noted' (reviewed by the Controller, with the Controller's own access reviewed by the CFO) | The Controller signed off the Q2 review (quarter ended 2025-12-31) on 2026-01-29 [A-05]. The signed workbook covers 44 accounts: the Controller reviewed 43, and the Controller's own account was reviewed by someone else, the CFO [A-05]. The CFO reviewed 1 of the 44 accounts and is neither the Controller nor the Assistant Controller, so that review was not performed by one of the designated reviewers [A-05].
Conclusion: Exception noted [A-05]. |
| Q2-A4 | Flagged access removed on time | [model] UNCITED_CLAIM: "The Controller signed off the Q2 review on 2026-01-29, covering 44 accounts: the" | The Controller signed off the Q2 review on 2026-01-29, covering 44 accounts: the Controller reviewed 43 and the CFO reviewed the Controller's own account. The Controller requested removal of one account, U-131 [A-05]. IT ticket CHG-2314 removed GL-Prod access for U-131 and was closed on 2026-02-03, 5 calendar days after the 2026-01-29 sign-off and within the 14-day limit [A-05][A-06].

Conclusion: No exception noted [A-06]. |
| Q3-A1 | Review completed on time | [model] UNCITED_CLAIM: "The signed workbook covers 45 accounts." | The Controller signed off the Q3 review on 2026-04-10, before the 2026-04-15 deadline. [A-08] The signed workbook covers 45 accounts. The Controller reviewed 44 of them, and the CFO reviewed the Controller's own account. [A-08] The Controller requested removal of accounts U-140 and U-152, but this passage does not show whether or when IT removed them, so removal timing is not addressed in Test A1. [A-08]

Conclusion: No exception noted [A-08]. |
| Q3-A2 | Appropriate reviewer | [model] CONCLUSION_CONFLICT: draft says 'Exception noted', but re-performance shows 'No exception noted' (reviewed by the Controller, with the Controller's own access reviewed by the CFO) | The Controller signed off the Q3 review on 2026-04-10, and the signed workbook covers 45 accounts [A-08]. The Controller reviewed 44 of the 45 accounts and did not review their own account [A-08]. The CFO reviewed the Controller's own account (1 of 45), and the CFO is not one of the permitted reviewer roles (Controller or Assistant Controller) [A-08].
Conclusion: Exception noted [A-08]. |
| Q3-A4 | Flagged access removed on time | [judgment] EXCEPTION_FOUND: U-152 removed 34 days after the review (limit 14 days); the auditor evaluates it | The Controller signed off the Q3 review on 2026-04-10 and requested removal of two accounts, U-140 and U-152 [A-08]. Ticket CHG-2391 removed U-140's GL-Prod access and was closed on 2026-04-16, 6 days after the review and within the 14-day limit that ended 2026-04-24 [A-09]. Ticket CHG-2458 removed U-152's GL-Prod access and was closed on 2026-05-14, 34 days after the 2026-04-10 review and after the 2026-04-24 limit [A-10].
Conclusion: Exception noted [A-10]. |
| Q4-A2 | Appropriate reviewer | [model] CONCLUSION_CONFLICT: draft says 'Exception noted', but re-performance shows 'No exception noted' (reviewed by the Assistant Controller, with the Assistant Controller's own access reviewed by the CFO) | The Assistant Controller signed off the Q4 review (quarter ended 2026-06-30) on 2026-07-08, and the signed workbook covers 46 accounts [A-12]. The Assistant Controller, a permitted reviewer, reviewed 45 of those accounts, and the Assistant Controller's own account was not self-reviewed [A-12]. The Assistant Controller's own account was reviewed by the CFO, who is not one of the permitted reviewers (Controller, Assistant Controller) [A-12]. No removals were requested [A-12].

Conclusion: Exception noted [A-12]. |
| Q4-A3 | Complete, system-generated population | [process] MISSING_EVIDENCE: A-11 is not system-generated, so the completeness of this information produced by the entity (IPE) cannot be relied on; request the system report with its parameters | The spreadsheet IT emailed on 2026-07-02 lists 46 GL-Prod users, but it has no report name or parameters showing how it was produced, so the evidence does not show it is a system-generated listing [A-11]. The Assistant Controller signed off the Q4 review on 2026-07-08 on a workbook covering 46 accounts, of which the Assistant Controller reviewed 45 and the CFO reviewed the Assistant Controller's own account [A-12]. The Assistant Controller requested no removals [A-12]. Conclusion: Unable to conclude [A-11]. |
| Q4-A4 | Flagged access removed on time | [model] UNCITED_CLAIM: "The Assistant Controller signed off the Q4 review on 2026-07-08."<br>[model] CONCLUSION_CONFLICT: draft says 'Unable to conclude', but re-performance shows 'No exception noted' (no removals were requested) | The Assistant Controller signed off the Q4 review on 2026-07-08. The signed workbook covers 46 accounts: the Assistant Controller reviewed 45, and the CFO reviewed the Assistant Controller's own account [A-12]. The Assistant Controller requested no removals, so no removal dates are available to compare against the 14-day window [A-12]. The workbook does not say whether the CFO flagged any removal for the one account the CFO reviewed, so the population of flagged accounts cannot be confirmed as empty from this evidence [A-12].

Conclusion: Unable to conclude [A-12]. |

## Conclusion on the control

- [judgment] JUDGMENT_CALL: concluding on ITGC-AC-03 is the auditor's call. 2 exception(s) across 4 samples (Q2-A1, Q3-A4); 1 item(s) awaiting evidence (Q4-A3).

## Sign-off

| Role | Name | Date |
|---|---|---|
| Prepared by | Frank Akah (drafted with qdraft, claude:claude-sonnet-5-5) | 2026-12-08 |
| Reviewed by | | |
