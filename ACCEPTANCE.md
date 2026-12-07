# Acceptance standard: when is AI output good enough to rely on?

Technical accuracy tells you a draft is usually right. A reviewer needs to know when it is right enough to put their name to it, and when the AI should stop and hand the decision to a person.

**The test:** could an experienced reviewer with no connection to the work follow what the AI did and why? Auditors already hold their own documentation to that test, so AI output should meet it too.

That breaks into five checks. Each one is enforced in code and measured.

| Check | What it means | Questionnaire scenario | Audit scenario | Pass bar |
|---|---|---|---|---|
| **1. Grounded** | Every claim cites evidence the drafter was actually given, and says no more than it | `UNCITED_CLAIM`, `UNKNOWN_CITATION`, `OVERCLAIM` | `UNCITED_CLAIM`, `UNKNOWN_CITATION`, scoped to this sample's evidence | No uncited claim, unknown citation or overclaim reaches the output |
| **2. Sufficient and current** | The evidence covers the right period and can be relied on | `NO_EVIDENCE`, `STALE_EVIDENCE` (older than 365 days) | `MISSING_EVIDENCE`: listing not system-generated, produced outside the window, ticket missing | Nothing is concluded from missing, stale or unreliable evidence |
| **3. Knows when to stop** | Judgment calls go to a named person, with the reason | `SENSITIVE_TOPIC` | `EXCEPTION_FOUND`, `JUDGMENT_OVERREACH`; the control conclusion is always routed | No severity, materiality or commitment decision is made by the drafter |
| **4. Measured on what hurts** | Score the error that costs the most, not average accuracy | Unsafe auto-answers | Missed exceptions; conclusions without reliable evidence | **Zero** on the known-answer set, and every injected fault caught by its matching check |
| **5. Reproducible** | Someone else can follow and re-run it later | Run record | Run record, plus the re-performance basis for each test | Model, prompt fingerprint, inputs, thresholds and every decision recorded |

In the audit scenario the gate does not grade the draft's wording. It **re-performs** each test from the evidence and compares its own result with the draft's conclusion. A draft that says "No exception noted" when re-performance finds one is a `CONCLUSION_CONFLICT`: the most dangerous error, and the first one the chaos drafter injects.

## Model, process or judgment

Every routed item is labelled, because each class has a different fix:

| Class | Meaning | Fix |
|---|---|---|
| **model** | The evidence was there, and the draft misused it | The prompt, retrieval or model |
| **process** | The evidence was missing, stale or unreliable | The evidence or the workflow. A better model will not help |
| **judgment** | A person owns this decision by design | Nothing. The gate is working |

On the clean sample runs, no routed item is a model error. Everything that went to a person was an evidence gap or a judgment call. Under the chaos drafter, every injected fault shows up as a model error. Keeping the classes apart stops a team from tuning the model to fix a process problem.

## Setting the bar with practitioners

The numbers above are the floor. In a real engagement I would:

1. **Build the golden set from completed work.** Use engagements or questionnaires that experienced reviewers already signed off, so the known answers reflect practitioner judgment.
2. **Agree the pass bar before testing.** For anything material the bar is zero misses, and a person still reviews. For low-risk drafting, a few misses can be acceptable if a reviewer catches them in seconds.
3. **Inject the errors that matter.** Prove each check catches the failure it exists for.
4. **Re-run on every change.** A new model, prompt or evidence set means a new evaluation, compared through the run records.
5. **Keep counting after release.** Reviewer edits and rejections are the live measure of quality, and each one becomes a new test case.

## What this standard does not yet cover

- How accurately facts are extracted from source documents. The audit scenario takes them as given.
- Sampling methodology and sample sizes.
- Agreement between reviewers, or between an LLM grader and practitioners.
- Scale. The sample sets are small and synthetic. They show the method; they are not a benchmark.
