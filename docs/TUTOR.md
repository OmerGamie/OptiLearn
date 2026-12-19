# One question before investigation

After the first prediction is committed, **Reflect** shows one question. The learner can keep that prediction or submit one revision with a reason. Either action closes the opportunity. Opening and cancelling the editor leaves the same question in place. No response deadline, countdown, extra hint, additional text box or follow-up question applies to either selector. The pair's closing rule is a separate practice activity.

The [question bank](../optilearn/tutor.py) is local and deterministic. It uses hand-written English rules. There is no AI model, external service, diagnostic score or learner classification stored separately.

## Two ways to choose the question

Start the [lab](../README.md#run-locally) normally for `rules-v1`. To compare with fixed general reflection, run this instead after setup.

```sh
OPTILEARN_TUTOR=general .venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

Use a fresh browser session or reset the pair. The setting applies on server startup to new predictions. Unset selects rules. Any explicit value other than `rules` selects general reflection. The learner cannot choose a selector via a request. Both use the same question position, heading, keyboard focus, first-answer summary and self-paced controls. The question is associated with the focused heading and review form. See [desktop](evidence/p32-review-1440.png), [tablet](evidence/p32-review-1024.png) and [phone](evidence/p32-review-390.png).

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

These matches describe words in a reason. They cannot establish what a learner believes. A careful explanation can contain the same words as a misconception. A synonym, implicit contradiction, unfamiliar language or negation can be missed. A brief guess may be too short to trigger the evidence question. Instruction detection is incomplete by design. The fixed wording boundary keeps a missed instruction from generating a custom reply. No probability, accuracy or effect on learning is established.

## Access, persistence and scoring

Both selection and resumption require practice, an exact sensor mission ID and the review stage. All other contexts are denied, including all eight assessment versions even if labelled practice. Denial takes precedence over neutral fallback. The application offers no prompt endpoint or assessment interface. Practice accepts no query parameters or extra command fields. The server derives the active mission and step under the session lock. A valid practice session can still use ordinary practice. No study access control or learner allocation exists.

A first prediction and the selected question ID commit in the same transaction before any question reaches the browser. Reload, retry or reopening the database reuses that ID, including after a selector change. Missing or unavailable IDs resolve to the neutral question. Reset starts a new attempt. See [data handling](DATA.md) for the limited information the saved ID can convey.

Selectors receive no grade, choice, speed prediction, confidence, previous feedback, revisions, trace or key. The scoring module is separate. Review neither scores an explanation nor supplies a verdict. The subsequent practice trace and debrief still use the existing contract checks.

## Developer view

Generate a standalone [diagnostic page](evidence/p32-diagnostic-1024.png) from nine fixed synthetic examples.

```sh
mkdir -p build
.venv/bin/python -m optilearn.tutor_demo > build/tutor.html
```

Open `build/tutor.html` locally. It shows the general question, rule or fallback, selected wording, ID and review status. The [generator](../optilearn/tutor_demo.py) accepts no arguments, reads no session or learner data and never uses standard input. The HTML has no scripts, forms or network dependencies. It is outside the web root. Reserve separate cases for evaluation.

See [test commands and results](evidence/p32-checks.md).
