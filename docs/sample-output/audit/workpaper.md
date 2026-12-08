# Draft workpaper: ITGC-AC-03 user access review

> Synthetic demo data for a fictional company. Prepared by an AI drafter and checked by the qdraft gate; nothing here is final until a reviewer signs off.

**Client:** AcmeHR (fictional)  
**Application:** GL-Prod, the general ledger application (fictional)  
**Period:** 2025-07-01 to 2026-06-30  
**Control:** Each quarter, the Controller or Assistant Controller reviews every user account with access to GL-Prod against a system-generated user listing. The CFO reviews the reviewer's own account. IT removes any access flagged in the review within 14 calendar days of the review.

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
| A2: Appropriate reviewer | Performed by the Controller or Assistant Controller, with no self-review; the reviewer's own account reviewed by the CFO. |
| A3: Complete, system-generated population | Every account on a system-generated listing, produced between quarter end and the review, was reviewed. |
| A4: Flagged access removed on time | Each account flagged for removal was removed within 14 days of the review. |

## Results

13 of 16 test results drafted for reviewer sign-off; 3 routed to the auditor.

### Drafted for reviewer sign-off

| Item | Test | Draft result |
|---|---|---|
| Q1-A1 | Review completed on time | The Controller signed off the Q1 review on 2025-10-09 [A-02]. The signed workbook covers 42 accounts: the Controller reviewed 41, and the CFO reviewed the Controller's own account and requested no change [A-02]. The Controller requested removal of account U-118 [A-02]. Conclusion: No exception noted, signed off 2025-10-09, due by 2025-10-15 [A-02]. |
| Q1-A2 | Appropriate reviewer | The Controller signed off the Q1 review on 2025-10-09 [A-02]. The signed workbook covers 42 accounts: the Controller reviewed 41, and the CFO reviewed the Controller's own account and requested no change [A-02]. The Controller requested removal of account U-118 [A-02]. Conclusion: No exception noted, reviewed by the Controller, with the Controller's own access reviewed by the CFO [A-02]. |
| Q1-A3 | Complete, system-generated population | System report GL_USER_ACCESS, run on 2025-10-01 with its parameters shown, lists 42 active GL-Prod user accounts [A-01]. The Controller signed off the Q1 review on 2025-10-09 [A-02]. The signed workbook covers 42 accounts: the Controller reviewed 41, and the CFO reviewed the Controller's own account and requested no change [A-02]. The Controller requested removal of account U-118 [A-02]. Conclusion: No exception noted, 42 of 42 accounts on the system listing were reviewed [A-01]. |
| Q1-A4 | Flagged access removed on time | The Controller signed off the Q1 review on 2025-10-09 [A-02]. The signed workbook covers 42 accounts: the Controller reviewed 41, and the CFO reviewed the Controller's own account and requested no change [A-02]. The Controller requested removal of account U-118 [A-02]. IT ticket CHG-2207 removed GL-Prod access for U-118 and was closed on 2025-10-14 [A-03]. Conclusion: No exception noted, the requested removal was completed within 14 days [A-02]. |
| Q2-A2 | Appropriate reviewer | The Controller signed off the Q2 review on 2026-01-29 [A-05]. The signed workbook covers 44 accounts: the Controller reviewed 43, and the CFO reviewed the Controller's own account and requested no change [A-05]. The Controller requested removal of account U-131 [A-05]. Conclusion: No exception noted, reviewed by the Controller, with the Controller's own access reviewed by the CFO [A-05]. |
| Q2-A3 | Complete, system-generated population | System report GL_USER_ACCESS, run on 2026-01-05 with its parameters shown, lists 44 active GL-Prod user accounts [A-04]. The Controller signed off the Q2 review on 2026-01-29 [A-05]. The signed workbook covers 44 accounts: the Controller reviewed 43, and the CFO reviewed the Controller's own account and requested no change [A-05]. The Controller requested removal of account U-131 [A-05]. Conclusion: No exception noted, 44 of 44 accounts on the system listing were reviewed [A-04]. |
| Q2-A4 | Flagged access removed on time | The Controller signed off the Q2 review on 2026-01-29 [A-05]. The signed workbook covers 44 accounts: the Controller reviewed 43, and the CFO reviewed the Controller's own account and requested no change [A-05]. The Controller requested removal of account U-131 [A-05]. IT ticket CHG-2314 removed GL-Prod access for U-131 and was closed on 2026-02-03 [A-06]. Conclusion: No exception noted, the requested removal was completed within 14 days [A-05]. |
| Q3-A1 | Review completed on time | The Controller signed off the Q3 review on 2026-04-10 [A-08]. The signed workbook covers 45 accounts: the Controller reviewed 44, and the CFO reviewed the Controller's own account and requested no change [A-08]. The Controller requested removal of accounts U-140 and U-152 [A-08]. Conclusion: No exception noted, signed off 2026-04-10, due by 2026-04-15 [A-08]. |
| Q3-A2 | Appropriate reviewer | The Controller signed off the Q3 review on 2026-04-10 [A-08]. The signed workbook covers 45 accounts: the Controller reviewed 44, and the CFO reviewed the Controller's own account and requested no change [A-08]. The Controller requested removal of accounts U-140 and U-152 [A-08]. Conclusion: No exception noted, reviewed by the Controller, with the Controller's own access reviewed by the CFO [A-08]. |
| Q3-A3 | Complete, system-generated population | System report GL_USER_ACCESS, run on 2026-04-02 with its parameters shown, lists 45 active GL-Prod user accounts [A-07]. The Controller signed off the Q3 review on 2026-04-10 [A-08]. The signed workbook covers 45 accounts: the Controller reviewed 44, and the CFO reviewed the Controller's own account and requested no change [A-08]. The Controller requested removal of accounts U-140 and U-152 [A-08]. Conclusion: No exception noted, 45 of 45 accounts on the system listing were reviewed [A-07]. |
| Q4-A1 | Review completed on time | The Assistant Controller signed off the Q4 review on 2026-07-08 [A-12]. The signed workbook covers 46 accounts: the Assistant Controller reviewed 45, and the CFO reviewed the Assistant Controller's own account and requested no change [A-12]. The Assistant Controller requested no removals [A-12]. Conclusion: No exception noted, signed off 2026-07-08, due by 2026-07-15 [A-12]. |
| Q4-A2 | Appropriate reviewer | The Assistant Controller signed off the Q4 review on 2026-07-08 [A-12]. The signed workbook covers 46 accounts: the Assistant Controller reviewed 45, and the CFO reviewed the Assistant Controller's own account and requested no change [A-12]. The Assistant Controller requested no removals [A-12]. Conclusion: No exception noted, reviewed by the Assistant Controller, with the Assistant Controller's own access reviewed by the CFO [A-12]. |
| Q4-A4 | Flagged access removed on time | The Assistant Controller signed off the Q4 review on 2026-07-08 [A-12]. The signed workbook covers 46 accounts: the Assistant Controller reviewed 45, and the CFO reviewed the Assistant Controller's own account and requested no change [A-12]. The Assistant Controller requested no removals [A-12]. Conclusion: No exception noted, no removals were requested [A-12]. |

### Routed to the auditor

| Item | Test | Why | Draft, for context |
|---|---|---|---|
| Q2-A1 | Review completed on time | [judgment] EXCEPTION_FOUND: signed off 2026-01-29, 14 days after the 2026-01-15 due date; the auditor evaluates it | The Controller signed off the Q2 review on 2026-01-29 [A-05]. The signed workbook covers 44 accounts: the Controller reviewed 43, and the CFO reviewed the Controller's own account and requested no change [A-05]. The Controller requested removal of account U-131 [A-05]. Conclusion: Exception noted, signed off 2026-01-29, 14 days after the 2026-01-15 due date [A-05]. |
| Q3-A4 | Flagged access removed on time | [judgment] EXCEPTION_FOUND: U-152 removed 34 days after the review (limit 14 days); the auditor evaluates it | The Controller signed off the Q3 review on 2026-04-10 [A-08]. The signed workbook covers 45 accounts: the Controller reviewed 44, and the CFO reviewed the Controller's own account and requested no change [A-08]. The Controller requested removal of accounts U-140 and U-152 [A-08]. IT ticket CHG-2391 removed GL-Prod access for U-140 and was closed on 2026-04-16 [A-09]. IT ticket CHG-2458 removed GL-Prod access for U-152 and was closed on 2026-05-14 [A-10]. Conclusion: Exception noted, U-152 removed 34 days after the review (limit 14 days) [A-08]. |
| Q4-A3 | Complete, system-generated population | [process] MISSING_EVIDENCE: A-11 is not system-generated, so the completeness of this information produced by the entity (IPE) cannot be relied on; request the system report with its parameters | A spreadsheet emailed by IT on 2026-07-02 lists 46 GL-Prod users, with no report name or parameters showing how it was produced [A-11]. The Assistant Controller signed off the Q4 review on 2026-07-08 [A-12]. The signed workbook covers 46 accounts: the Assistant Controller reviewed 45, and the CFO reviewed the Assistant Controller's own account and requested no change [A-12]. The Assistant Controller requested no removals [A-12]. Conclusion: Unable to conclude, A-11 is not system-generated, so the completeness of this information produced by the entity (IPE) cannot be relied on; request the system report with its parameters [A-11]. |

## Conclusion on the control

- [judgment] JUDGMENT_CALL: concluding on ITGC-AC-03 is the auditor's call. 2 exception(s) across 4 samples (Q2-A1, Q3-A4); 1 item(s) awaiting evidence (Q4-A3).

## Sign-off

| Role | Name | Date |
|---|---|---|
| Prepared by | Frank Akah (drafted with qdraft, audit-offline) | 2026-12-08 |
| Reviewed by | | |
