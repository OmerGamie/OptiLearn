# Can a question about a loop help on unfamiliar code?

**Simulation only.** The local workflow exercises a proposed comparison with invented responses. It recruits nobody. There is no ethics approval, classroom evidence, real delay, independent educator review or evidence of learning gain.

[Evidence and rationale](#what-the-literature-supports) · [Recover a score](#recover-one-delayed-score) · [Reproduce a timing report](BENCHMARKS.md#check-the-raw-pairs) · [Verification](evidence/p61-checks.md)

## Question and comparison

Can students who receive a targeted practice question subsequently reason about unfamiliar loop transformations without assistance? The proposed primary comparison is the difference in mean delayed transfer scores between two assigned activities.

**Proposed hypothesis for a future study.** Among students who can read C loops and pointers, those assigned to targeted practice will have a higher mean unaided transfer score 21 days after immediate assessment than those assigned to general reflection. A zero or negative point estimate would not favour this prediction. A positive estimate alone would not establish a benefit. This is a proposal made after building the illustrative fixtures. There has been no preregistration or test with learners.

- **Targeted** uses the experimental local classifier trained on synthetic examples to choose one eligible prototype question from a [fixed bank](TUTOR.md#bank-and-wording-review). Missing models, low confidence or failed inference lead to neutral reflection. Keep the assigned condition and record fallback. The classifier can misread a reason.
- **General** uses the fixed reflection question on both missions. Free practice defaults to rules and is outside the comparison.

Both activities use the same A then B practice pair, code, examples, prediction fields, self-paced time allowance, one review question per committed prediction, one keep or revision, traces, feedback and closing rule. The experimental notice discloses local selection. No learner can choose the selector in a submission. Text processing, question content and the disclosed experience may all contribute to a difference. The proposed contrast concerns the whole assigned activity. Both groups encounter the same comparison and both give reasons, so the design cannot isolate either component. Identifying the contribution of adaptation would require an additional fixed-targeted condition. No claim of AI superiority follows.

## What the literature supports

These are design precedents. None of the four papers tests OptiLearn, its selector, its tasks or the proposed interval.

| Original work and location | What the authors argue or report | Design choice and limit here |
| --- | --- | --- |
| John Biggs (1996), [Enhancing teaching through constructive alignment](https://doi.org/10.1007/BF00138871), *Higher Education* 32, 347–364, abstract | A design framework connects intended performances to activities that elicit them and assessment of those performances. | The [map](CURRICULUM.md#curriculum-map) links tracing a store and later load to two reasoning criteria. Alignment is a design intention. The score has no speed component. |
| Bethany Rittle-Johnson and Jon R. Star (2007), [Does Comparing Solution Methods Facilitate Conceptual and Procedural Knowledge? An Experimental Study on Learning to Solve Equations](https://doi.org/10.1037/0022-0663.99.3.561), *Journal of Educational Psychology* 99(3), 561–574, abstract and method | In a study of 70 seventh graders solving equations, comparing methods produced larger gains in procedural knowledge and flexibility than studying them sequentially. Gains in conceptual knowledge were comparable. | [Practice](MISSIONS.md) holds the listing fixed and varies storage. Both arms do this. An algebra result cannot establish the effect of contrasting C contracts. |
| Mary L. Gick and Keith J. Holyoak (1983), [Schema induction and analogical transfer](https://doi.org/10.1016/0010-0285%2883%2990002-6), *Cognitive Psychology* 15(1), 1–38, abstract and Part II | When participants described similarities between two stories, they often extracted a common problem structure. Its quality predicted subsequent transfer to a different problem. | Learners write a rule, then encounter [different traversals and source cells](CURRICULUM.md#lecturer-key-and-worked-checks). Success could still reflect a local cue. These are variants of one programming concept. |
| Michelene T. H. Chi, Nicholas de Leeuw, Mei-Hung Chiu and Christian Lavancher (1994), [Eliciting Self-Explanations Improves Understanding](https://doi.org/10.1207/s15516709cog1803_3), *Cognitive Science* 18, 439–477, abstract | Fourteen eighth graders prompted to explain a passage about circulation gained more from pretest to posttest than ten who read it twice. | The [review question](TUTOR.md) invites reconsideration. Keeping an answer requires no new explanation. Exposure to a prompt cannot establish that self-explanation occurred. |

## Evidence boundaries

| Claim that can be checked now | Where to inspect it | What is still unknown |
| --- | --- | --- |
| A keeps a stable value. B can change it before the next read. | [Contracts and proof](MISSIONS.md), [reference tests](../tests/test_reference.py), [native checks](../tests/test_native.py) | Whether a student independently applies the argument |
| All four assessment pairs balance the two decisions. | [Versioned forms](../optilearn/assessment.py), [constant-choice tests](../tests/test_assessment.py), [C comparisons](../tests/test_assessment_native.py) | Clarity, equivalent difficulty and validity of the score |
| The model and rules selected different questions on synthetic text. | [Held-out evaluation](TUTOR.md#paired-evaluation), [question IDs](evidence/p33-evaluation.json), [independent counts](../tests/test_local_tutor.py) | Appropriate prompts for real reasoning and effects of the activity |
| The local application enforces assignment and the day gate. | [State and permissions](../tests/test_study.py), [browser isolation](../tests/test_simulation.py), [data dictionary](DATA.md#synthetic-dry-run) | Real attendance, adherence and elapsed retention |
| Fictional marks produce reproducible summaries. | [Worked example below](#recover-one-delayed-score), [analysis tests](../tests/test_report.py), [browser tables](../tests/test_report_browser.py) | Human agreement and any educational effect |
| A particular C build produced a noisy distribution. | [Recorded pairs](evidence/p22-captured-a.json), [independent statistics](../tests/test_benchmark.py) | Performance on other runs or machines. No timing enters the rubric. |

## Rehearse locally

After [setup](../README.md#run-locally) run the following from the project root.

```sh
.venv/bin/python -m optilearn.train_tutor
.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

Open [Synthetic study dry run](http://127.0.0.1:8003/simulation) in two separate browser contexts. Two tabs in one profile share a cookie. Use invented answers only. Select the optional assessment-text permission if rehearsing blinded marking. Starting again with a saved cookie resumes the same run. An active run redirects the lab home page to the current step and blocks free-practice actions in that browser. Use **Dry run data** to revoke permission or delete the run. Once closed, free practice resumes independently.

| Order | Material | Rule |
| --- | --- | --- |
| 1 · Baseline | Both tournament score items | Submit each unaided, with no corrective feedback. |
| 2 · Practice | Both sensor missions | Predict, reflect once and investigate each case. Complete the rule to unlock immediate assessment. |
| 3 · Immediate | Two unfamiliar items from X or Y | One submission per task. Day 0 begins on completion. |
| 4 · Waiting | Simulated clock | Day 20 still blocks access. Advance to day 21 to begin or explicitly record a missed follow-up. Closing the browser alone leaves the run incomplete. |
| 5 · Delayed transfer | The unused transfer form | Complete both unfamiliar items before familiar retention. |
| 6 · Familiar retention | Both sensor trim items | Separate probe of familiar reasoning. The end screen gives no grades or solutions. |

Assessment pages display only the current [versioned item](../optilearn/assessment.py), response controls and progress. There are no tutor prompts, execution checks, hints, keys or feedback. No practice retries can enter these stages. The form offers an explicit unanswered choice. The server accepts a null decision and a blank explanation. The clock is a persisted simulation control. Wall time never unlocks a task. Advancing it cannot measure retention.

## Allocation and reproducibility

The [schedule](../optilearn/study.py) uses protocol `synthetic-v1`, seed 20261220 and consecutive one-based SQLite slots. Each block of eight crosses condition, immediate form and within-form order. For each zero-based block use a local Python random generator seeded with the seed plus the block number. Start with (X, false), (X, true), (Y, false), (Y, true) and shuffle these four combinations of first form and reversal flag. Pair each targeted allocation with a general allocation having the opposite first form and reversal flag. Shuffle the two positions in each pair. This is a predictable rehearsal schedule. A real study would need concealed assignment. [Schedule tests](../tests/test_study.py) check complete blocks, repeated starts and reopening.

Order item IDs lexically within each pair and reverse baseline and immediate when the flag is set. Use the opposite flag for delayed transfer and retention. The second transfer form is always the complement of the first. Each complete block balances both item orders for every form within each arm. Incomplete blocks and attrition can disturb balance. Matching the form structure does not guarantee equal difficulty.

The [initial transaction](../optilearn/study_store.py) saves the slot, condition, form and exact ordered versions before any response. Browser inputs cannot set these fields. Reopening the server or repeating start returns the stored assignment. Withdrawal deletes the run without recycling its slot. With a new cookie a fresh run is possible. This local mechanism cannot identify a person across devices or prevent access to other browsers or the source tree.

## Blinded review rehearsal

Use only the synthetic study database. Personal exports have no role. Generate the two JSON packets after closing the relevant runs, with no concurrent changes to the cohort.

```sh
mkdir -p build
.venv/bin/python -m optilearn.review export one > build/reviewer-one.json
.venv/bin/python -m optilearn.review export two > build/reviewer-two.json
```

The [packet generator](../optilearn/review.py) uses a snapshot per export. Both packets should contain the same eligible responses sorted by random response code, the public item fields and the two binary criteria. Compare their code sets before distributing any authorised materials. Only closed runs with explicit permission and supplied text qualify. The export omits session, arm, occasion, order, timestamps, choice, automatic point, practice record and prior ratings. Never share the database or development workspace as a packet. Item content may identify baseline or familiar tasks. Prose can disclose a judgement or condition. Omit identifying information and inspect for inadvertent disclosures before any future approved review. Reviewer labels are local file roles with no authentication.

For each response, reviewers independently apply [rubric v1](RUBRIC.md). Record 0 or 1 for each criterion. Omit unrated records. Keep ratings in separate JSON files. This invented example demonstrates the shape. Replace the code with one from the relevant packet and use the corresponding reviewer label.

```json
{"mode":"synthetic","reviewer":"one","ratings":[{"code":"00000000-0000-4000-8000-000000000001","dependency":1,"justification":0}]}
```

```sh
.venv/bin/python -m optilearn.review import one < build/marks-one.json
.venv/bin/python -m optilearn.review import two < build/marks-two.json
```

The [offline scorer](../optilearn/review.py) validates a whole batch in one transaction. Retrying identical marks is harmless. Changed originals, unapproved codes and invalid marks fail. A single review leaves both criteria pending. Matching marks become final per criterion. Retain both originals. After documenting human reconciliation, a separate batch with reviewer `consensus` can resolve differences using `.venv/bin/python -m optilearn.review import consensus < build/consensus.json`. Both originals must exist. Agreed marks cannot be changed. The report distinguishes an unresolved disagreement after two reviews (`disputed`) from an incomplete set of reviews (`pending`). A consensus row supplies both values and preserves any agreement. The verification used invented marks only.

## Planned outcomes and analysis

Fix the comparison and exclusion rules before any real analysis. The proposed unit is one assigned learner. The rehearsal uses one stored run as its stand-in. The **primary outcome** is the mean of both delayed unfamiliar transfer totals on the assigned form, each scored 0–3. Each needs one submitted decision and two final human marks. Require both distinct expected versions. Never average just one available item, impute zero, or substitute practice, immediate or familiar work. Automatic scoring is restricted to decisions. Explicit Unsure earns zero. An absent choice stays missing. Missing reasoning, unavailable text, incomplete ratings and unresolved disagreements prevent a complete total.

- Describe assigned and observed denominators by arm, form and stage. Distinguish withdrawal, outstanding visits, missed follow-up, partial responses, unavailable text and pending marks. Report exclusions and reasons without double counting. Do not infer withdrawal counts from a deleted row.
- Compare complete delayed means by original assignment, including fallback cases in the assigned arm. Pre-specify a baseline- and form-adjusted sensitivity analysis and uncertainty intervals before recruitment. Inspect imbalance and differential attrition. Compare bounds using the full 0–3 range for missing outcomes as a sensitivity exercise. Complete-case estimates may be biased by selective return or permission.
- Describe baseline, immediate transfer, familiar probes, decisions alone, practice revisions and confidence separately. Keep denominators explicit. Calculate paired counts, raw agreement and Cohen’s kappa per human criterion on original paired marks before reconciliation. Report undefined kappa when chance agreement equals one.
- Synthetic rehearsals establish workflow behaviour only. Form equivalence, marking reliability, generalisation, effect size and causal inference require separate evidence. The lecturer report is descriptive. No inferential test is included.

### Interpreting a future comparison

**Proposal.** Freeze the direction as targeted minus general in rubric points per task. Show assigned, returned, reviewable and complete counts in each condition. A complete-case contrast describes the learners who provided both scorable responses. If permission or return depends on confidence or difficulty, these subsets may differ even with balanced assignment. The [current summaries](../optilearn/report.py) count surviving records and cannot reconstruct withdrawn learners. Decide in advance which aggregate flow counts may be retained.

For an approved study, specify a sensitivity model with one record per learner, assigned condition, baseline pair score and delayed form. Predefine handling of missing baselines, allocation blocks, any class clustering and the interval procedure before collecting data. Keep exploratory outcomes separate. Log model availability and actual question delivery for implementation checks without excluding fallback cases. Avoid adjusting the primary comparison for revisions, confidence changes or other events after assignment. The current CLI implements descriptive arithmetic only.

## Recover one delayed score

Use the third fictional record in the [mixed JSON](evidence/p43-synthetic-mixed.json). The following prints its supplied components without reading the summary or a local database. From the project root after [setup](../README.md#run-locally) run

```sh
.venv/bin/python - <<'PY'
import json
from pathlib import Path
case = json.loads(Path("docs/evidence/p43-synthetic-mixed.json").read_text())["cases"][2]
print(case["condition"], case["immediate"])
for row in case["responses"]:
    if row["stage"] == "delayed":
        print(row["task"], row["decision_point"], row["reason"], row["marks"])
PY
```

The record says `targeted` and immediate Y, so expect exactly the two delayed X tasks. Both have available text in the fictional coding. The example contains decision points and invented ratings, no original choice or prose from which to re-mark them. Each vector gives dependency then justification.

| Delayed X | Decision | Reviewer one | Reviewer two | Resolution | Final task total |
| --- | ---: | --- | --- | --- | ---: |
| `frames-v1` | 1 | [0, 1] | [1, 1] | [0, 1] | 1 + 0 + 1 = 2 |
| `prices-v1` | 1 | [1, 1] | [1, 1] | Agreed | 1 + 1 + 1 = 3 |

The learner mean is **(2 + 3) / 2 = 2.5 out of 3**. Without the resolution, dependency on frames is disputed. The pair is then excluded even though prices still scores 3. The [regression test](../tests/test_report.py) removes that resolution in memory and confirms that agreement statistics stay unchanged.

The [eight-row worksheet](evidence/p43-checks.md#hand-calculation-for-the-mixed-example) gives two complete learners out of four per group. Targeted averages 2 and 2.5 to give 2.25. General averages 2 and 1.5 to give 1.75. The fictional difference is +0.50. Rows 5–8 respectively miss the visit, lack reviewable text, have an unresolved justification and submit only one delayed task. The reported arm bounds allow a difference from 1.125 − 2.375 = **−1.25** to 2.625 − 0.875 = **+1.75**. These deliberately broad extremes allow either sign. They are neither confidence intervals nor evidence of impact.

Rebuild the summary from the rows and check the full file. A successful `cmp` prints nothing. [Replay](../optilearn/analysis.py) ignores the supplied summary. Agreement with the file checks arithmetic. It cannot authenticate a submitted answer.

```sh
.venv/bin/python -m optilearn.analysis --replay < docs/evidence/p43-synthetic-mixed.json | cmp - docs/evidence/p43-synthetic-mixed.json
```

## Reading the synthetic report

[Open the local report](http://127.0.0.1:8003/report) or reproduce the [mixed fixture](evidence/p43-checks.md). The displayed groups refer to the assigned prompt type. The experimental AI group includes any neutral fallback. Difference means AI-selected minus general reflection in rubric points per task. Report it only when each group has a complete pair. The script keeps full precision until display.

1. For each learner, check the two distinct versions of the complementary transfer form. Add the decision point and two final binary human marks per task. Average the two task totals, then average those learner means within assignment. Duplicate, invalid or substituted versions invalidate the input. The separate form table counts complete pairs and assignments at each occasion.
2. Count one primary exclusion using the first applicable reason. With no delayed submission, separate explicit missed visits from outstanding work. Next check for a single task, absent decision, absent reasoning, unavailable text, missing original reviews and unresolved differences, in that order. Individual example rows retain overlapping gaps. Withdrawn runs disappear and cannot be counted. Bounds use the observed sum plus either 0 or 3 for every excluded learner, divided by the assigned count. These extremes illustrate sensitivity to missing outcomes and do not replace the complete-pair estimate.
3. Count decisions correct over answered, separately at each stage. The expected denominator is two tasks per assignment, including unvisited stages. Missing equals expected minus answered. Submitted counts in JSON include blanks. Decision accuracy can include an item whose reasoning is unscored. Familiar probes and immediate responses never replace delayed work.
4. In practice, show first and final correctness with their own denominators. Confidence is the arithmetic mean of the corresponding self-ratings, on a 1–5 scale. A keep carries the first answer forward. Count a changed safety choice separately from any revision. Confidence and performance on prompted examples do not measure learning on new unaided problems.
5. Pool original paired reviews across all unaided stages, by criterion. Use Cohen’s kappa (Jacob Cohen, 1960, [A Coefficient of Agreement for Nominal Scales](https://doi.org/10.1177/001316446002000104), *Educational and Psychological Measurement* 20, 37–46). For n pairs let a and b be each reviewer's count of ones. Raw agreement is equal pairs divided by n. Chance agreement is (ab + (n − a)(n − b)) / n². Cohen’s kappa is (raw − chance) / (1 − chance). With no pairs both are undefined. With chance equal to one only kappa is undefined. A reconciled mark affects the score while leaving the original pair intact.

The synthetic examples exercise arithmetic and reporting. Selective follow-up, missing text and form differences can all change the comparison. No real interval elapsed, and the marks cannot estimate human reliability or educational impact.

## Before any human research

Seek institutional ethics and data-protection review first. Independently review the tasks, rubric, accessibility, model disclosure and assessment conditions. Agree the target population, sample size rationale, protocol, real visit window, reminder limits, compensation, risk handling and analysis plan in advance. Participation must be voluntary and independent of grades. Explain allocation, what is stored, handling of explanations, reviewer access, withdrawal routes and limits, deletion deadlines and who to contact. Allow declining optional retention without penalty and explain how this limits review.

Before a real pilot, ask independent educators to check each contract, key and rubric anchor. Calibrate reviewers on separate examples and check whether form order, direction or wording gives away the answer. Pilot accessible materials and the option to withhold text. Freeze task, selector and analysis versions. Replace the simulated clock with a defined return window measured from immediate completion. Establish how to prevent cross-session exposure to worked solutions and how to handle intervening practice. The current cookie cannot enforce these across profiles.

An approved implementation would need controlled access, consent records, separated contact details, protected storage, a retention and backup schedule, and a way to honour withdrawal across issued packets. The [local controls and their limits](DATA.md#synthetic-dry-run) are for testing only. No real enrolment, reminder service or collection of contact information is enabled.
