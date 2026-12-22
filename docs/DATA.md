# Practice records and personal exports

OptiLearn runs on loopback. Use synthetic explanations and leave out personal details. Only the [synthetic rehearsal](#synthetic-dry-run) accepts assessment submissions. There is no real enrolment or automatic marking of reasoning. The server never sends explanations to an external model.

## What the controls do

Open **Privacy and exports** below the current practice action. See the [tablet](evidence/p41-privacy-1024.png) and [phone](evidence/p41-privacy-390.png) views.

- **Off** is the default. The local server validates a prediction or revision reason (1–500 characters after trimming). The first reason can guide one practice question. The browser displays text from page memory and clears it on reload. No raw reason is saved by default. Question IDs and model metadata can still suggest a broad topic.
- **Save future reasons for this pair** enables one purpose, personal review through a download. Only new reasons submitted under the current permission can be saved. Older prose cannot be recovered. Reload still clears the on-screen copy. The closing rule (1–240 characters) always stays transient. Its completion is recorded. Nothing here permits training, research or disclosure to a reviewer.
- **Download JSON** or **Download CSV** returns the current pair, including any saved reasons. Empty practice has one start event. Partial histories are valid. Keep files private. The app does not write downloads to the server's filesystem.
- **Stop saving and erase saved reasons** switches off retention and removes text across both missions in one transaction. Decisions and progress survive. Reload to clear page memory. Other open tabs can still display their temporary copy until reloaded. Enabling again cannot bring old reasons back.
- **Reset and replay** discards the pair, history and permission. The browser keeps its cookie and gets a fresh export ID and A attempt. Only the previous active attempt ID remains for reset retries.
- **Delete this session** asks for confirmation. It removes the pair, settings and events, expires the cookie and loads a fresh blank session. It leaves unrelated sessions alone. Neither deletion nor withdrawal can recall downloads already requested, external copies or backups.

## Scope and retention

An opaque, random HTTP-only SameSite Strict session cookie lets this browser resume on the same host. It is a local access token. Cookies can span ports. Anyone sharing the browser profile or with filesystem access may see records. The exported session UUID is independent of that cookie. Do not serve the project directory or expose the server publicly.

The application keeps the current pair until reset or deletion. There is no background expiry. Clearing the cookie first can leave unreachable records. Delete before closing a shared session. To remove **all** practice data administratively, stop the server and remove `data/practice.sqlite3` and its SQLite sidecars. This affects every local browser. Manage downloaded files and backups separately.

The practice and synthetic databases are separate local, unencrypted files. On the tested macOS and Ubuntu systems, [startup](../optilearn/database.py) sets owner-only permissions (`0600`) and requires rollback journals in DELETE mode, including on [reopening an existing file](../tests/test_database.py). Store transactions enable SQLite secure deletion. Withdrawal sets the separate reason column to null. [Tests](../tests/test_events.py) scan the database and remaining sidecars for synthetic markers. The checks cover application storage after commit. They cannot establish forensic erasure from the filesystem, snapshots, process memory or other software.

## Storage and migration

[PracticeStore](../optilearn/store.py) checks SQLite `user_version` on startup. A fresh database and a version 1 database both reach version 2 transactionally. Unknown versions fail closed. Version 1 snapshots expand into ordered events marked `migration`. They preserve saved IDs, first choices, decisions, completions and known prompt metadata. The original timestamps, missing question IDs and unidentified selectors stay unavailable. Recorded times on these rows indicate migration. No old explanation or execution result is reconstructed.

| Table | Responsibility |
| --- | --- |
| `practice` | Browser session and mission key, typed JSON snapshot of the attempt and previous reset ID. No raw text. |
| `history` | One browser session linked to a fresh public UUID, current permission for personal export and a monotonically increasing permission revision within the pair. |
| `events` | Session, sequence, UTC stamp, attempt ID, kind and versioned structured payload. Optional reason stored in a separate column. Unique session/sequence and session/attempt/kind. Deleting history cascades to events. |

A write lock covers validation, first selection, history append and snapshot update. Retries return the saved step. Conflicting choices and stale attempts fail. A grant requires the fixed purpose, current attempt, matching revision and a strict boolean. An opted-in reason also requires the current permission revision when submitted. Missing permission on the submission keeps the reason transient. A stale revision cannot restore withdrawn text. Repeated withdrawal is harmless.

The web layer performs bounded execution outside this lock. A second guarded write attaches the first available view reference to the corresponding committed action. It never recreates a deleted row or replaces a recorded engine. A crash or export between these writes can leave execution fields null. Reload can supply the current view. This is evidence of a prepared view only. It cannot establish which examples someone read.

## Version 1 export dictionary

The [typed contract and replay function](../optilearn/events.py) define one JSON array in sequence order. Each entry includes the following fields. Null means unavailable or inapplicable. A missing action has no event. No grade or answer key is exported.

| Fields | Meaning |
| --- | --- |
| `schema_version`, `mode`, `origin` | Integer 1. Practice rows are `live` or `migration`. Separate `synthetic` rows are always `fixture`. |
| `session_id`, `task_version`, `attempt_id` | Pair UUID, `sensor-a-v1` or `sensor-b-v1`, and a distinct UUID for each mission attempt. |
| `event_id`, `sequence`, `recorded_at` | Event UUID, consecutive integer starting at 1, timezone-aware UTC timestamp. If the clock stalls or goes backwards, advance by one microsecond. These times cannot measure learning or reliable durations. |
| `condition`, `form`, `assessment_stage` | Reserved nulls. Practice selector settings do not assign study conditions. |
| `kind` | `start` begins A or B, `predict` records the first choice, `keep` or `revise` finalises it, `finish` opens debrief and `reflect` completes the pair. |
| `response` | Only for predict and revise. Contains submission UUID and `answer` with prediction (Safe, Unsafe, Unsure), speed (Faster, Similar, Slower, Uncertain) and integer confidence 1–5. Keep inherits the first answer. |
| `selector`, `bank`, `question_id` | Prediction only. `rules-v1`, `general-v1`, `tfidf-softmax-v1` or `unknown`. The [bank](TUTOR.md) is `questions-v1`. A known ID identifies fixed wording. |
| `model` | Experimental predictions only. Version, top topic confidence 0–1 if computed, and optional fallback reason. Codes are `invalid_input`, `instructions`, `low_confidence`, `model_unavailable`, `topic_unavailable` and `selector_error`. Model confidence is separate from the learner's confidence. |
| `evidence_id`, `engine`, `capture` | `examples-v1` covers [three, one and zero readings](../optilearn/missions.py) on keep or revise. A finish uses `debrief-v1` for those checks, B finish uses `pair-v1` for both main examples and single-reading B. Engine is `python` or `native-checked`. Only eligible checked A can reference [p22-captured-a](evidence/p22-captured-a.json). B timing stays blocked. |
| `reason`, `purpose` | Trimmed text and `personal-export-v1` only for a retained prediction or revision. Both are null otherwise. |

CSV uses UTF-8, a fixed header, quoted comma-separated fields, CRLF record endings and empty cells for nulls. The response becomes `submission`, `prediction`, `speed`, `confidence`. Model fields become `model_version`, `model_confidence`, `fallback_reason`. The sole free-text column `reason_json` starts every non-empty cell with literal `text:` followed by an ASCII-escaped JSON string. This keeps leading formula operators, control characters and line breaks inside data. Decode a non-empty cell with `json.loads(cell[5:])` outside the spreadsheet. Import as comma-separated text. Decoded prose remains untrusted. Use JSON for replay.

## Reproduce a synthetic pair

The [fixture generator](../optilearn/fixtures.py) reads no database, uses fixed synthetic IDs and times, and atomically replaces each file in the ignored `build/synthetic/` directory. These are demonstration events only. They cannot be loaded into practice through a web endpoint.

```sh
.venv/bin/python -m optilearn.fixtures
.venv/bin/python - <<'PY'
from pathlib import Path
from pydantic import TypeAdapter
from optilearn.events import Event, reconstruct
rows = TypeAdapter(list[Event]).validate_json(Path("build/synthetic/pair-v1.json").read_bytes())
pair = reconstruct(rows)
print(len(rows), pair.a.first.answer.prediction, pair.a.final.prediction,
      pair.b.revision, pair.b.reflected)
PY
```

Expected output is `9 Unsafe Safe keep True`. Replay checks order, identity, mission progression and legal transitions. It never invokes a model or needs raw reasoning. The checks are structural and do not authenticate edited files.

## Logs and review limits

The browser posts text in request bodies. Normal Uvicorn access logs can include connection details, method, URL and response status. Keep prose out of URLs. The application logs no bodies, model inputs, vectors or selector exceptions. Operational output stays separate from practice and fixtures. The C runner gets only bounded example data. Developer timing reports carry build and machine details with no learner identifiers.

There is no human research collection. The lecturer report uses separate synthetic examples. Personal downloads are unsuitable for blinded review. Without separately authorised reasoning, dependency and justification cannot be human-rated. Preserve missing and pending marks as specified in the [rubric](RUBRIC.md). Before any human research, seek institutional ethics and data-protection review covering purpose, voluntary consent, withdrawal, restricted access, blinded marking, retention deadlines, backup handling and deletion verification. No approval or educational effect is claimed.

## Synthetic dry run

The separate [protocol](RESEARCH.md) is for synthetic rehearsals only. The form requires confirmation but cannot determine whether text is invented. Use invented text. The unchecked permission at start applies only to saving synthetic assessment explanations for offline blinded marking. No personal export permission is used. Practice reasons and the closing rule always stay transient in this workflow. Optional assessment text is trimmed, limited to 500 characters and stored only when permission is enabled. Blank reasoning is missing. Supplied text without retention leaves a presence flag and unavailable human marks.

The HTTP-only SameSite Strict session cookie `optilearn_synthetic` is independent of the practice cookie. Its value is excluded from packets. The local file `data/synthetic-study.sqlite3` has its own schema version 1. Free-practice schema 2 and event format 1 remain unchanged. No synthetic study records enter practice exports or the deterministic example files.

| Table | Records |
| --- | --- |
| `runs` | Non-recycled integer slot, browser token, participant UUID and current typed state. The state includes protocol version, immutable allocation and ordered task versions, current phase, step UUID, within-pair position, simulated day, permission and the practice pair while active. |
| `steps` | Participant UUID, increasing sequence, random event UUID, ordered UTC recording time, action, attempt or step UUID and versioned synthetic details. These include condition, phase, form, simulated day and applicable task, decision context, selector and execution references. Clock events record the next simulated day separately. |
| `responses` | Assessment event UUID as random response code, version, decision or null, automatic decision point or null, reason presence and separately permitted explanation. No grades from stored runs reach the browser. |
| `ratings` | Response code and immutable original marks per reviewer, with a separate optional resolution row. Each supplied dependency and justification value must be an integer 0 or 1. Absence of a row gives no rating. |

The [study writer](../optilearn/study_store.py) records the phase and form **before** each transition. For transfers the form names are `transfer-x` and `transfer-y`. Follow the persisted allocation rather than inferring order from the catalogue. A prediction event in practice stores the assigned selector version, question ID, bank and optional model metadata. A fallback does not change the condition. An assessment `answer` event joins to exactly one response by `steps.event_id = responses.code`. The same code joins the optional ratings and identifies the explanation in each [offline packet](../optilearn/review.py). Keep this link private. The packets omit the selected decision, stored point and assignment.

The database persists until explicitly cleared. Under **Dry run data**, revoking permission removes all saved assessment prose and ratings for the run and prevents future retention. Original choices, presence flags, assignment and progress remain. Withdrawal deletes the run and cascades to steps, responses and ratings. A fresh start gets a fresh slot. A deletion does not remove files already exported. Store review packets under ignored local paths and delete them after use. The program never sends them to other people.

Losing the cookie can make a run unreachable through the UI. For a fully fresh rehearsal, stop the server and move the synthetic file and any sidecars to a private archive outside the project, or remove them if all synthetic runs may be discarded. Keep the free-practice database separate. There are no user accounts, reviewer authentication, expiry jobs or real visit schedules. Operational access logs contain request paths and statuses. The supported forms send text only in the body.

## Synthetic lecturer examples

The [example JSON](evidence/p43-synthetic-mixed.json) uses schema version 1, mode `synthetic`, protocol `synthetic-v1` and a named fixture. It contains no stored run, participant or event identifiers, prose, assessment choices or keys. Example rows are invented directly as coded observations. They have no link to practice exports or review packets.

| Field | Meaning |
| --- | --- |
| `cases` | One row per fictional assignment, with condition, immediate form, phase, practice and responses. Delayed form is the complement. |
| `practice` | Version, first and final correctness points and confidence, action and safety-choice change flag. Before a keep or revision the final fields are null. |
| `responses` | Stage, task version, decision point or null, reason availability and binary marks by role in dependency then justification order. An absent role supplied no marks. |
| `summary` | Counts, complete-pair means, exclusions and extreme bounds by arm, stage and transfer form. Includes delayed difference, practice summaries and paired reviewer statistics. Undefined means or statistics are null. |
| `source` | For the optional offline database command only, `local-study` replaces the example name and the output omits cases. |

### From a stored response to the report

The [analysis reader](../optilearn/analysis.py) uses `has_reason` and whether the explanation column is null. A missing decision is always null, even with scorable reasoning. A supplied wrong decision or Unsure gives 0. A correct decision gives 1. A participant can finish the visit and still lack a score.

| Evidence at analysis time | Report field or exclusion | Treatment |
| --- | --- | --- |
| No explanation supplied | `reason=missing`, `missing_reason` | Neither reasoning criterion is scored. |
| Supplied but declined or revoked retention | `reason=unavailable`, `unavailable` | Presence survives. No prose or ratings remain in the store. |
| Available, fewer than two original reviews | `reason=available`, `pending` | No final human marks. A single review never counts towards agreement. |
| Both reviews, unresolved difference | `disputed` | Preserve agreed criteria and exclude the incomplete score. |
| Both reviews agree or a valid consensus resolves differences | Two final binary marks | Add the decision if present. Use originals only for agreement. |

Exclusion codes describe the first applicable problem across a pair. A missed visit, outstanding work, partial pair or missing decision takes precedence over the reasoning states above. [Full ordering and worked rows](RESEARCH.md#reading-the-synthetic-report) distinguish these counts from individual field availability. In a synthetic example `available` represents a fictional status. No explanation can be retrieved from the downloaded report. Its rows are independent of the event fixture `pair-v1.json`.

The offline command reads one snapshot of a synthetic database. It uses explanation presence only. A new snapshot reflects revocation and withdrawal. Small aggregates can still disclose individual patterns. Keep any such output local under ignored storage, discard after inspection and regenerate after permission changes. No deletion can recall prior copies. Only the deterministic fictional examples belong in evidence. Human research would require a separate disclosure review.
