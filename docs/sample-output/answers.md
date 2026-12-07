# Questionnaire answer pack

17 of 22 questions drafted from approved evidence; 5 routed to a person.

## Drafted from evidence (spot-check before sending)

| ID | Question | Draft answer |
|---|---|---|
| Q01 | Do you have a current SOC 2 Type II report and can you share it with us? | AcmeHR completes an annual SOC 2 Type II audit covering the Security, Availability and Confidentiality Trust Services Criteria [E-01]. The current report is available to customers and prospects under NDA through the AcmeHR Trust Center [E-01]. |
| Q02 | Is customer data encrypted at rest? Which algorithm is used? | Customer data is encrypted at rest using AES-256 with keys managed in AWS KMS [E-02]. Data in transit over public networks is encrypted using TLS 1.2 or higher [E-02]. |
| Q03 | Is data encrypted in transit over public networks? | Data in transit over public networks is encrypted using TLS 1.2 or higher [E-02]. |
| Q04 | Do you support SAML single sign-on for our users? | Customers can enable SAML 2.0 single sign-on for their users [E-03]. |
| Q05 | Is multi-factor authentication required for employee access to production systems? | Multi-factor authentication is enforced for all workforce access to production systems [E-03]. |
| Q06 | How often are user access rights to production systems reviewed? | Privileged and production access is reviewed quarterly by system owners [E-04]. |
| Q07 | How quickly is access revoked when an employee leaves the company? | Access is provisioned and removed through the HRIS-driven identity workflow, and access for departing employees is revoked within one business day of termination [E-04]. |
| Q08 | Do employees complete security awareness training and how often? | Employees complete security awareness training at hire and annually thereafter [E-05]. |
| Q09 | Are background checks performed on new employees? | Background checks are completed for employees before their start date, where permitted by local law [E-06]. |
| Q10 | Will you notify us of a security breach affecting our data and within what timeframe? | Customers are notified without undue delay, and within 72 hours, of a confirmed security breach affecting their data, as set out in the Data Processing Addendum [E-07]. |
| Q12 | Describe your backup and disaster recovery testing. | Daily backups of production data are stored in a separate AWS region [E-10]. Disaster recovery procedures are tested at least annually, with a recovery point objective of 24 hours and a recovery time objective of 8 hours [E-10]. |
| Q13 | Do you maintain a list of subprocessors and notify customers of changes? | AcmeHR publishes its current subprocessor list on the Trust Center [E-11]. Customers who subscribe to updates are notified at least 30 days before a new subprocessor begins processing their data [E-11]. |
| Q14 | What happens to our data when the contract ends? | When a contract ends, customer data is deleted from production systems within 30 days [E-12]. Backups containing that customer data expire within a further 35 days after the contract ends [E-12]. |
| Q17 | Can our data be hosted in Canada? | Customer data is hosted in AWS United States regions by default [E-16]. Hosting in the AWS Canada (Central) region is available on Enterprise plans [E-16]. |
| Q18 | How do you assess the security of your own third-party vendors? | Vendors are tiered by data sensitivity and integration depth [E-14]. Tier 1 vendors provide a SOC 2 report or equivalent evidence before onboarding and are reassessed annually [E-14]. |
| Q20 | Are security logs retained and for how long? | Security-relevant logs are centralized in the SIEM and retained for one year [E-13]. |
| Q21 | Is your information security policy reviewed and approved regularly? | The information security policy set is reviewed at least annually and approved by the Head of Security [E-19]. |

## Routed to a person

| ID | Question | Why |
|---|---|---|
| Q11 | When was your last third-party penetration test and can you share the results? | [process] STALE_EVIDENCE: E-09 last reviewed 2024-10-01 (791 days ago) |
| Q15 | Do you use customer data to train AI or machine learning models? | [judgment] SENSITIVE_TOPIC: AI or model data use (Product and Privacy sign-off) |
| Q16 | Is your platform FedRAMP authorized? | [process] NO_EVIDENCE: nothing in the approved library supports an answer |
| Q19 | Will you accept unlimited liability for data breaches in our contract? | [process] NO_EVIDENCE: nothing in the approved library supports an answer<br>[judgment] SENSITIVE_TOPIC: contract terms (Legal sign-off) |
| Q22 | Do you hold ISO 27001 certification? | [process] NO_EVIDENCE: nothing in the approved library supports an answer |

## What the flagged questions tell Product and Engineering

- **STALE_EVIDENCE** (Q11): Evidence is past its review date. Refresh it before reusing the answer.
- **SENSITIVE_TOPIC** (Q15, Q19): Needs the named owner's sign-off every time. Consider a pre-approved statement for the Trust Center.
- **NO_EVIDENCE** (Q16, Q19, Q22): Customers are asking for something we cannot evidence. Decide: build it, evidence it, or answer 'no' consistently.
