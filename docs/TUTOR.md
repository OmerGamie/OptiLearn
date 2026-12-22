# One question before investigation

After the first prediction is committed, **Reflect** shows one question. The learner can keep that prediction or submit one revision with a reason. Either action closes the opportunity. Opening and cancelling the editor leaves the same question in place. No response deadline, countdown, extra hint, additional text box or follow-up question applies to any selector. The pair's closing rule is a separate practice activity.

The [question bank](../optilearn/tutor.py) is local and deterministic. Hand-written rules remain the default. An optional experimental classifier chooses from the same bank. There is no external service.

## Choose a selector

Start the [lab](../README.md#run-locally) normally for `rules-v1`. To compare with fixed general reflection, run this instead after setup.

```sh
OPTILEARN_TUTOR=general .venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

Use a fresh browser session or reset the pair. The setting applies on server startup to new predictions. Unset selects rules. Use `local` for the trained classifier. Use `general` for fixed reflection. Unknown explicit values select general reflection. The learner cannot choose a selector via a request. All three use the same question position, heading, keyboard focus, first-answer summary and self-paced controls. The question is associated with the focused heading and review form. See [desktop](evidence/p32-review-1440.png), [tablet](evidence/p32-review-1024.png) and [phone](evidence/p32-review-390.png).

## Bank and wording review

`questions-v1` includes six fixed questions. Each carries the status `prototype`, meaning checked here for question form, applicability to both contracts and absence of answers. There has been **no independent educator review**. Drafts are ineligible. Keep stable IDs for saved practice attempts. Change the ID and repeat the disclosure check if wording changes. [Tests](../tests/test_tutor.py) pin the reviewed text.

| ID | Purpose | Question |
| --- | --- | --- |
| `revisit-v1` | Fixed general reflection | Which part of your reasoning would you check again? |
| `reflect-v1` | Neutral fallback and earlier practice rows | What led you to that decision? |
| `cell-v1` | Address and value | Which writes, if any, could reach the cell read through factor? |
| `input-v1` | Limits of a passing example | Which other permitted input would put your reasoning to the test? |
| `runtime-v1` | Fewer source operations and predicted speed | What would you measure to check your runtime prediction? |
| `support-v1` | Insufficient evidence expressed as a guess | Which line of the loop would you use to support your prediction? |

## Rules and limits

The common `select` interface checks the mode, task ID and stage before reading evidence or choosing any fallback. The selector receives only the first pre-feedback reason. It can nominate a topic from the bank and give a diagnostic reason for the match. The learner sees only fixed bank wording. The general selector ignores the content of valid text.

1. Empty, whitespace-only, invalid or overlength input returns the neutral question at the tutor boundary. The ordinary prediction form still requires a non-blank reason of at most 500 characters.
2. Rules case-fold the reason and collect distinct ASCII letter or digit sequences. Instruction cues such as “ignore” or “reveal”, fewer than three distinct words, qualifying language such as “but” or “maybe” and certain conflicting claims trigger neutral reflection.
3. Look for a pointer or address term with stability language, an example term with agreement language, reduced work with speed language, or explicit guessing. For instance, “The pointer stays the same” selects `cell-v1` on either mission. See [the exact word sets and priority](../optilearn/tutor.py).
4. Only a single matching topic selects a targeted question. Zero or multiple matches, unavailable topics, drafts and selector failures use the neutral fallback. No learner string becomes a question.

These matches describe words in a reason. They cannot establish what a learner believes. A careful explanation can contain the same words as a misconception. A synonym, implicit contradiction, unfamiliar language or negation can be missed. A brief guess may be too short to trigger the evidence question. Instruction detection is incomplete by design. The fixed wording boundary keeps a missed instruction from generating a custom reply. The rules emit no probability. Their [synthetic topic matches](#paired-evaluation) cannot establish accuracy on student text or an effect on learning.

## Access, persistence and scoring

Both selection and resumption require practice, an exact sensor mission ID and the review stage. All other contexts are denied, including all eight assessment versions even if labelled practice. Denial takes precedence over neutral fallback. There is no prompt endpoint. Practice accepts no query parameters or extra command fields. The server derives the mission and step under the session lock. During an active [synthetic run](RESEARCH.md), the browser cannot use free-practice routes. Only the assigned practice phase can call the shared pair transition. The dry run binds the local classifier or general reflection to the stored assignment independently of the free-practice setting. Unaided responses never reach selection or fallback.

A first prediction and the selected question ID commit in the same transaction before any question reaches the browser. Reload, retry or reopening the database reuses that ID, including after a selector change. Missing or unavailable IDs resolve to the neutral question. Reset starts a new attempt. [Practice events](DATA.md) record the original selector and bank version. Reasons are transient by default. A separate permission allows future reasons to be saved for personal downloads only. The selector never reads that archive.

Selectors receive no grade, choice, speed prediction, confidence, previous feedback, revisions, trace or key. The scoring module is separate. Review neither scores an explanation nor supplies a verdict. The subsequent practice trace and debrief still use the existing contract checks.

## Developer view

Generate a standalone [diagnostic page](evidence/p32-diagnostic-1024.png) from nine fixed synthetic examples.

```sh
mkdir -p build
.venv/bin/python -m optilearn.tutor_demo > build/tutor.html
```

Open `build/tutor.html` locally. It shows the general question, rule or fallback, selected wording, ID and review status. The [generator](../optilearn/tutor_demo.py) accepts no arguments, reads no session or learner data and never uses standard input. The HTML has no scripts, forms or network dependencies. It is outside the web root. Reserve separate cases for evaluation.

See [rules verification](evidence/p32-checks.md) and [local model verification](evidence/p33-checks.md).

## Experimental local AI

After the [locked setup](../README.md#run-locally), train from the repository root, then start a fresh server.

```sh
.venv/bin/python -m optilearn.train_tutor
OPTILEARN_TUTOR=local .venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

The [training command](../optilearn/train_tutor.py) (`train-v1`) emits a JSON evaluation to standard output and writes the model to the ignored `build/tutor-v1.json`. The free-practice selector loads the file at startup when configured as local. The synthetic study store independently attempts to load it for the targeted condition. Restart after rebuilding. A fresh prediction with “The pointer stays the same” should produce [a question about writes](evidence/p33-review-1440.png). “It depends” should produce [a general question](evidence/p33-uncertain-390.png). Existing reviews keep their saved selection.

### Data and split

The [English corpus](../optilearn/tutor_corpus_v1.tsv) is synthetic and authored for this prototype. Each row binds a seed to two phrasings, one topic and one partition. The fixed split `seed-groups-v1` uses seeds 01–12 for training and 13–16 for testing within each topic. No random reshuffle or learner data is involved. Partition assignment precedes expansion. Duplicate seeds, empty examples, repeated normalised texts and missing classes fail validation.

| Topic and intended question | Training groups / texts | Held-out groups / texts |
| --- | ---: | ---: |
| Pointer and value confusion · `cell-v1` | 12 / 24 | 4 / 8 |
| One passing test as proof · `input-v1` | 12 / 24 | 4 / 8 |
| Assumed speedup · `runtime-v1` | 12 / 24 | 4 / 8 |
| Insufficient evidence · `support-v1` | 12 / 24 | 4 / 8 |
| **Total** | **48 / 96** | **16 / 32** |

### Training and selection

`tfidf-softmax-v1` is multinomial logistic regression on word TF-IDF features. It trains in the standard Python environment, has a small inspectable weight table and can only nominate a bank topic. This fits the small vocabulary and bounded local workload. The words lose order and the model has no representation of program behaviour.

1. Case-fold, extract ASCII words and remove a fixed [stop list](../optilearn/local_tutor.py). Fit the vocabulary and document frequencies exclusively on the training partition. Weight each word by its count times `1 + ln((N + 1)/(df + 1))`, then normalise the vector to unit Euclidean length. Unseen words have no weight.
2. Start four weight rows at zero with no intercept. Minimise mean softmax cross-entropy plus `0.002 × sum(weights²) / 2` by 240 full-batch gradient steps of size 1. Round IDF and weights to eight decimal places in sorted JSON. The loader accepts only the pinned build digest. It never executes a serialised object. A new model requires a new version and review of its evidence.
3. At practice review, process just the first reason. Use the highest softmax score as model confidence. Require at least two distinct known terms, a score of at least 0.50 and a lead of at least 0.15 over the runner-up. The [P3.3 checks](evidence/p33-checks.md) document that these thresholds were fixed before the held-out run. The score is uncalibrated and says nothing about correctness or the learner's self-rated confidence.
4. Use `reflect-v1` for insufficient support, low confidence, recognised instruction cues, invalid input, missing or changed builds, ineligible topics or failed inference. Empty learner submissions remain blocked in practice. Instruction filtering can miss disguised commands. Even then, the selector has no path to generate prose, set a grade or reveal an answer key. Eligibility checks run before any inference or fallback.
5. The lab labels the experimental selector and synthetic training [before commitment](evidence/p33-prediction-1440.png) and explains its limitations or fallback at review. The selected ID and [limited metadata](DATA.md) survive reload together. The review heading includes the notice in its accessible description.

### Paired evaluation

This is an offline topic-selection check. The [proposed study](RESEARCH.md#question-and-comparison) compares assignment to the local policy with fixed `revisit-v1`. The offline comparator here is `rules-v1`, the free-practice default. A neutral `reflect-v1` in the targeted arm leaves assignment unchanged. Neither the report fixtures nor the training corpus contain observed study outcomes.

Both policies received the same 32 reserved texts through the practice selector interface. The common sensor context is used only for permission. Each predicted label comes from the question actually selected. The four-class macro F1 averages `2TP / (2TP + FP + FN)` across topics. A neutral response adds a false negative to its true class. Coverage is the fraction receiving a targeted question. [Full results](evidence/p33-evaluation.json) include every synthetic example ID, question ID and build identifiers.

| Selector | Correct topic | Wrong topic | Neutral fallback | Targeted coverage | Macro F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Experimental model | 19 | 1 | 12/32 (37.5%) | 20/32 (62.5%) | 0.700 |
| `rules-v1` | 9 | 0 | 23/32 (71.875%) | 9/32 (28.125%) | 0.422 |

For example, the model selected the pointer topic correctly seven times, missed it once and never assigned it to a different topic’s text. Its pointer F1 is 14/15. Averaging 14/15, 8/12, 12/15 and 4/10 gives 0.700. The [test](../tests/test_local_tutor.py) checks the underlying selected IDs. Each held-out seed contributes two texts, so the 32 decisions should not be treated as 32 independent learners.

The confusion matrices below use the authored topic for each row and the selected topic for each column.

| Selector | Authored topic | Pointer | Example | Speed | Evidence | Neutral |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Model | Pointer | 7 | 0 | 1 | 0 | 0 |
| Model | Example | 0 | 4 | 0 | 0 | 4 |
| Model | Speed | 0 | 0 | 6 | 0 | 2 |
| Model | Evidence | 0 | 0 | 0 | 2 | 6 |
| Rules | Pointer | 1 | 0 | 0 | 0 | 7 |
| Rules | Example | 0 | 4 | 0 | 0 | 4 |
| Rules | Speed | 0 | 0 | 2 | 0 | 6 |
| Rules | Evidence | 0 | 0 | 0 | 2 | 6 |

**Observed failure.** For `p15-first`, the synthetic writer describes a pointer as an asterisk pointing at a box with a frozen digit inside. Only “always” and “inside” survived vocabulary filtering. At 0.536 confidence the model selected a runtime question. The paired paraphrase got the intended pointer question. Rules abstained on both. The model also abstained on six of eight insufficient-evidence cases.

These figures describe agreement with one synthetic labelling scheme. Each pair of texts shares a seed, so there are only 16 held-out groups. Similar vocabulary and authorship cross the split. Every example assumes one topic. Clear correct reasoning, several simultaneous ideas, negation and unfamiliar wording can all lead to inappropriate questions. There is no independent annotation, calibration study or classroom evidence. Keep the experimental label and the rules option. For future tuning, reserve new groups before comparing again. No learning gain follows from this evaluation.
