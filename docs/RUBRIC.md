# Scoring unaided loop judgements · version 1

**Lecturer use only.** Apply the same rubric to each [versioned item](CURRICULUM.md#lecturer-key-and-worked-checks). Score the submitted choice once. Assess reasoning independently of that choice. Do not use confidence, speed predictions, prose length, tutor interaction or practice revisions.

| Criterion | 1 point | 0 points on supplied evidence | Who awards it |
| --- | --- | --- | --- |
| Decision | Safe for a valid move or Unsafe for an invalid one under this contract | Opposite decision or an explicit Unsure | [Decision key](../optilearn/rubric.py) |
| Dependency | Locates the repeated load and identifies the potentially relevant store and its order, or explains which writes cannot reach the source | Names a pointer or says “aliasing” without relating a store to that read, or identifies the wrong cell or order | Human |
| Justification | For safety, gives an argument covering every permitted input. For unsafety, demonstrates a permitted difference with concrete values or an equivalent derivation showing when outputs differ. | Gives only a matching example, invokes const or an unchanged address alone, changes the contract, or makes a claim contradicted by the calculation | Human |

Accept equivalent wording, indices or arithmetic in the text field. A safe argument must cover the empty case either explicitly or by a rule that applies vacuously when there are no reads or writes. A counterexample need only establish one difference. Full arrays are optional. A correct dependency with no demonstration can earn the dependency point alone. A correct paired calculation without an explanation of the shared cell can earn justification alone. A wrong tick loses the decision point even if the written reasoning is sound. A correct tick retains its point even if the reasoning is wrong.

## Missing, pending and complete

- Record an absent choice as missing. An explicit Unsure is an answered choice worth zero. Never infer a choice from prose.
- With no explanation, including whitespace alone, both human fields are missing. Do not enter zeros. If a reason was supplied but never retained or later revoked, record unavailable text and leave the human marks unset. With available text and fewer than two completed reviews both criteria are pending. After two independent reviews, finalise each agreement and keep each difference disputed until explicit resolution. Never reconstruct reasoning from practice.
- Only add the three points when all three exist. Otherwise the total is unavailable. Preserve any supplied component for separate description. The [scorer](../optilearn/rubric.py) takes a reason-presence flag and explicit marks. It neither reads text nor persists data. The [review layer](../optilearn/review.py) determines which marks are final. Each reviewer supplies both binary marks together or omits the response.

## Worked synthetic examples

On `frames-v1`, consider the choice **Unsafe** with this explanation.

> Starting with [6, 2, 5], the loop writes frames[2] first. That is where delay points. Both store 10 there. Next the original reads 10 and writes 2 + 10 = 12, while the proposal uses 5 and writes 7.

The decision earns 1 automatically. Before review the total is pending. If both reviewers independently award 1 for locating the first store and its later read, and 1 for the permitted difference at index 1, the total is **3/3**. These illustrative ratings are separate from the [invented report rows](RESEARCH.md#recover-one-delayed-score).

| Synthetic response | Decision | Dependency | Justification | Total |
| --- | --- | --- | --- | --- |
| Same choice and reason, one review [1, 1] only | 1 | Pending | Pending | Pending |
| Same choice, reviews [1, 1] and [1, 0] | 1 | 1 | Disputed | Unavailable |
| Same choice, explanation supplied without permission to retain it | 1 | Unavailable | Unavailable | Unavailable |
| Same item, Safe, “The first write targets the delay cell before the next read, but the address never moves so the value cannot change.” | 0 | 1 | 0 | 1 |
| Same item, Unsure, “It looks faster.” | 0 | 0 | 0 | 0 |
| Same item, Unsafe, no reason | 1 | Missing | Missing | Missing |
| Unanswered item, no choice and no reason | Missing | Missing | Missing | Missing |
| `prices-v1`, Safe, “Only the final store reaches the fee cell and that happens after the last load. Every load therefore sees the initial fee.” | 1 | 1 | 1 | 3 |

Each pair has exactly one valid move. Always accepting and always rejecting both earn **1/2 decision points**. Even granting all four human points would cap either strategy at **5/6** per pair, a mean of **2.5/3**. Without reasoning the pair has no complete total. [Tests](../tests/test_assessment.py) exercise both constant choices on all four pairs.

## Primary completeness rule and review plan

The planned primary outcome is the mean of the **two delayed unfamiliar transfer task totals** on the assigned form, on a 0–3 scale. Require both distinct expected item versions, both decisions and all four final human marks. For example, totals of 3 and 1 yield 2. If either task is missing, pending or unresolved, exclude the pair from that mean. Never average the one available task, impute zero, substitute a familiar probe or carry forward an immediate score. Report assigned, complete and excluded counts with reasons, including missing follow-up and unavailable reasoning. Keep baseline, immediate transfer, familiar retention and practice separate. A decision-only summary must identify its own denominator.

For blinded review, provide two independent reviewers with the same pseudonymous response code, item version, listing, contract, rubric and permitted explanation. Withhold identity, condition, occasion, practice history, selected choice, automatic score and the other reviewer's ratings. Use only text authorised for review. Retain the two original ratings per criterion. Report paired counts, raw agreement and Cohen's kappa separately for each binary criterion before reconciliation. Report undefined kappa when chance agreement is one. Resolve differences by documented consensus or retain the disputed status. Use agreed marks for the final score.

When a reason is present and a mark is absent, the arithmetic helper cannot tell why. The [report](../optilearn/report.py) uses text availability and reviewer records to [distinguish the cause](DATA.md#from-a-stored-response-to-the-report). A completed visit alone does not imply a score.

The [offline rehearsal](RESEARCH.md#blinded-review-rehearsal) exports permitted synthetic explanations and imports separate binary marks. Only agreement or a documented resolution finalises a criterion. Missing explanations cannot be rated. Supplied but unavailable text stays unscored. **No independent educator has reviewed the bank**. Synthetic check values provide no evidence of human agreement or learning gains.
