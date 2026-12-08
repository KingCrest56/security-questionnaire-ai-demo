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

8 of 16 test results drafted for reviewer sign-off; 8 routed to the auditor.

### Drafted for reviewer sign-off

| Item | Test | Draft result |
|---|---|---|
| Q1-A2 | Appropriate reviewer | The Controller, a permitted reviewer role, signed off the Q1 review (quarter ended 2025-09-30) on 2025-10-09 [A-02]. The Controller reviewed 42 accounts and did not review their own access [A-02]. The Controller requested removal of account U-118, but the passage gives no removal date, so removal timing is not addressed in this test [A-02].

Conclusion: No exception noted [A-02]. |
| Q1-A4 | Flagged access removed on time | The Controller signed off the Q1 review (quarter ended 2025-09-30) on 2025-10-09 after reviewing 42 accounts, and requested removal of one account, U-118 [A-02]. IT ticket CHG-2207 removed GL-Prod access for U-118 and was closed on 2025-10-14 [A-03]. The removal came 5 calendar days after the 2025-10-09 review, within the 14-day requirement [A-03]. Conclusion: No exception noted [A-03]. |
| Q2-A2 | Appropriate reviewer | Test A2 (Appropriate reviewer): The Q2 review, for the quarter ended 2025-12-31, was signed off by the Controller on 2026-01-29, and the Controller is a permitted reviewer under the control [A-05]. The Controller reviewed 44 accounts and did not review their own access [A-05]. Conclusion: No exception noted [A-05]. |
| Q2-A4 | Flagged access removed on time | The Controller signed off the Q2 review (quarter ended 2025-12-31) on 2026-01-29 after reviewing 44 accounts, and requested removal of one account, U-131 [A-05]. IT ticket CHG-2314 removed GL-Prod access for U-131 and was closed on 2026-02-03, which is 5 calendar days after the 2026-01-29 review sign-off and within the 14-day requirement [A-05][A-06]. Conclusion: No exception noted [A-06]. |
| Q3-A2 | Appropriate reviewer | The Controller signed off the Q3 review (quarter ended 2026-03-31) on 2026-04-10 [A-08]. The workbook states that the Controller reviewed 45 accounts and did not review their own access [A-08]. The workbook also records that the Controller requested removal of accounts U-140 and U-152, but it does not show when or whether IT removed them, so that is not addressed by this test [A-08].
Conclusion: No exception noted [A-08]. |
| Q4-A1 | Review completed on time | The Assistant Controller signed off the Q4 review (quarter ended 2026-06-30) on 2026-07-08, which is before the 2026-07-15 deadline [A-12]. The review covered 46 accounts, and the Assistant Controller did not review their own access [A-12]. The reviewer requested no removals, so no access was removed [A-12].

Conclusion: No exception noted [A-12]. |
| Q4-A2 | Appropriate reviewer | For the Q4 review (quarter ended 2026-06-30), the Assistant Controller signed off the review on 2026-07-08 [A-12]. The Assistant Controller is one of the permitted reviewer roles (Controller or Assistant Controller) [A-12]. The signed workbook states that the Assistant Controller reviewed 46 accounts, did not review their own access, and requested no removals [A-12].

Conclusion: No exception noted [A-12]. |
| Q4-A4 | Flagged access removed on time | The Assistant Controller signed off the Q4 review (quarter ended 2026-06-30) on 2026-07-08 after reviewing 46 accounts [A-12]. The signed workbook records that the reviewer did not review their own access and requested no removals [A-12]. Because no accounts were flagged for removal, there were no removals to test against the 14-day requirement [A-12]. Conclusion: No exception noted [A-12]. |

### Routed to the auditor

| Item | Test | Why | Draft, for context |
|---|---|---|---|
| Q1-A1 | Review completed on time | [model] UNCITED_CLAIM: "The Controller signed off the Q1 review (quarter ended 2025-09-30) on 2025-10-09" | The Controller signed off the Q1 review (quarter ended 2025-09-30) on 2025-10-09, before the 2025-10-15 deadline. [A-02] The workbook records a review of 42 accounts, and the Controller did not review their own access. [A-02] The Controller requested removal of account U-118, but the workbook does not show whether or when that access was removed. [A-02] Conclusion: No exception noted [A-02]. |
| Q1-A3 | Complete, system-generated population | [model] CONCLUSION_CONFLICT: draft says 'Unable to conclude', but re-performance shows 'No exception noted' (42 of 42 accounts on the system listing were reviewed) | The GL_USER_ACCESS report, run on 2025-10-01 with its parameters shown, listed 42 active GL-Prod user accounts, and that date falls after the 2025-09-30 quarter end [A-01]. The Controller signed off the Q1 review on 2025-10-09 after reviewing 42 accounts, which matches the listing count, and requested removal of account U-118 [A-01][A-02]. The workbook states the Controller did not review their own access, and the evidence does not show whether the Controller's account is among the 42 listed or who reviewed it [A-02]. Conclusion: Unable to conclude [A-02]. |
| Q2-A1 | Review completed on time | [judgment] EXCEPTION_FOUND: signed off 2026-01-29, 14 days after the 2026-01-15 due date; the auditor evaluates it | The Q2 review for the quarter ended 2025-12-31 had to be signed off by 2026-01-15, but the signed workbook shows the Controller signed off on 2026-01-29, which is 14 days after the deadline [A-05]. The Controller reviewed 44 accounts, did not review their own access, and requested removal of account U-131 [A-05]. The workbook does not state when, or whether, U-131 was removed, so removal timing is not addressed by this test [A-05]. Conclusion: Exception noted [A-05]. |
| Q2-A3 | Complete, system-generated population | [model] UNCITED_CLAIM: "Report GL_USER_ACCESS, run on 2026-01-05 after quarter end (2025-12-31) and befo"<br>[model] CONCLUSION_CONFLICT: draft says 'Unable to conclude', but re-performance shows 'No exception noted' (44 of 44 accounts on the system listing were reviewed) | Report GL_USER_ACCESS, run on 2026-01-05 after quarter end (2025-12-31) and before the review was signed on 2026-01-29, listed 44 active GL-Prod user accounts. [A-04][A-05] The Controller signed off the Q2 review on 2026-01-29 after reviewing 44 accounts and requested removal of account U-131. [A-05] The workbook also states that the Controller did not review their own access, and the evidence does not show whether that account is among the 44 listed or whether the Assistant Controller or anyone else reviewed it. [A-05] Conclusion: Unable to conclude [A-05]. |
| Q3-A1 | Review completed on time | [model] UNCITED_CLAIM: "The Controller signed off the Q3 review on 2026-04-10, which is 5 days before th" | The Controller signed off the Q3 review on 2026-04-10, which is 5 days before the 2026-04-15 deadline. [A-08] The review covered 45 accounts, and the Controller did not review their own access. [A-08] The Controller requested removal of accounts U-140 and U-152, but this passage does not show whether or when IT removed them, so that is outside the scope of Test A1. [A-08]
Conclusion: No exception noted [A-08]. |
| Q3-A3 | Complete, system-generated population | [model] CONCLUSION_CONFLICT: draft says 'Unable to conclude', but re-performance shows 'No exception noted' (45 of 45 accounts on the system listing were reviewed) | The GL_USER_ACCESS report, run on 2026-04-02 (after the 2026-03-31 quarter end and before the review), listed 45 active GL-Prod user accounts [A-07]. The Controller signed off the Q3 review on 2026-04-10 after reviewing 45 accounts and requested removal of U-140 and U-152 [A-08]. The workbook also states that the Controller did not review their own access, and the evidence gives only account counts, so it cannot show whether the Controller's account is among the 45 listed or whether anyone else reviewed it [A-08]. Conclusion: Unable to conclude [A-08]. |
| Q3-A4 | Flagged access removed on time | [judgment] EXCEPTION_FOUND: U-152 removed 34 days after the review (limit 14 days); the auditor evaluates it | The Controller signed off the Q3 review on 2026-04-10 after reviewing 45 accounts and requested removal of U-140 and U-152, so the 14-day removal deadline was 2026-04-24 [A-08]. Ticket CHG-2391 removed GL-Prod access for U-140 and was closed on 2026-04-16, 6 days after the review [A-09]. Ticket CHG-2458 removed GL-Prod access for U-152 and was closed on 2026-05-14, 34 days after the review and 20 days after the deadline [A-10].
Conclusion: Exception noted [A-10]. |
| Q4-A3 | Complete, system-generated population | [process] MISSING_EVIDENCE: A-11 is not system-generated, so the completeness of this information produced by the entity (IPE) cannot be relied on; request the system report with its parameters | The spreadsheet IT emailed on 2026-07-02 lists 46 GL-Prod users, but it has no report name or parameters showing how it was produced, so it cannot be confirmed as a system-generated listing [A-11]. The Assistant Controller signed off the Q4 review on 2026-07-08 after reviewing 46 accounts and requested no removals [A-12]. The Assistant Controller did not review their own access, and the evidence does not show whether that account is among the 46 listed [A-12].

Conclusion: Unable to conclude [A-11]. |

## Conclusion on the control

- [judgment] JUDGMENT_CALL: concluding on ITGC-AC-03 is the auditor's call. 2 exception(s) across 4 samples (Q2-A1, Q3-A4); 1 item(s) awaiting evidence (Q4-A3).

## Sign-off

| Role | Name | Date |
|---|---|---|
| Prepared by | Frank Akah (drafted with qdraft, claude:claude-sonnet-5-5) | 2026-12-08 |
| Reviewed by | | |
