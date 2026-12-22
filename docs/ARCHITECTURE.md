# Local practice lab

[FastAPI](../optilearn/web.py) serves the current practice step at `GET /`, accepts a typed JSON command at `POST /practice` and mounts only [local assets](../optilearn/static/) under `/static`. The server chooses the [mission, contract and inputs](../optilearn/missions.py). Pygments escapes the fixed [C listing](../optilearn/sensor.c) once for both missions. Only its token markup bypasses Jinja escaping. The server never invokes a compiler.

## Practice transitions

| Current step | Accepted action | Returned view |
| --- | --- | --- |
| Predict | `predict` with a submission ID, decision, speed, confidence and reason | First answer and one practice question |
| Review | `keep` or one `revise` with the same fields as a prediction | Python trace, C check status and saved predictions |
| Trace A | `finish` | Debrief with invariant and performance limitations |
| Debrief A | `next` | New B prediction with its own attempt ID |
| Trace B | `finish` | Both decisions, feedback and rule prompt |
| Pair review | `reflect` with a non-blank rule | Completed pair with a transient rule |
| After the first A prediction | `reset` for the active attempt | Empty A prediction with a new ID, B removed |

[Practice rules](../optilearn/practice.py) derive the step from immutable typed state. The [SQLite store](../optilearn/store.py) locks both missions in one write transaction. The presence of B selects it as current. No client mission selector is trusted. A repeated advance from the same completed A returns the current B without replacing it. Submission retries with the same ID and choices, repeated keep, finish, reflection completion and the most recent reset are idempotent. Conflicting choices, stale IDs and skipped steps receive HTTP 409. Malformed commands receive 422 without echoing input.

The server commits before rendering the [lab fragment](../optilearn/templates/lab.html). Only a finalised decision triggers the [Python simulation](../optilearn/reference.py) for that mission. The [trace](../optilearn/templates/trace.html) renders three bounded examples from independent runs. Native radio groups select the example and index locally. A status region announces the current reads, writes and outputs. The [pair summary](../optilearn/templates/results.html) checks both main inputs and B’s one-reading example again. See [mission notes](MISSIONS.md).

[Browser code](../optilearn/static/mission.js) activates controls, blocks duplicate submissions during a save, restores focus and keeps temporary reasons keyed by attempt and revision. The response policy restricts resources to this origin and prevents native form navigation. Reload renders the saved step. A restored history entry requests fresh state. See [local data handling](DATA.md).

## Practice history and privacy

The version 2 [store](../optilearn/store.py) migrates existing snapshots, commits each accepted transition and its event together, and guards the active pair with a single SQLite write lock. A new pair starts with a new export UUID and text saving disabled. The [version 1 event schema](../optilearn/events.py) also validates replay without calling the selector. Missing original timestamps on migrated attempts stay unknown. [Synthetic fixtures](../optilearn/fixtures.py) use a separate offline generator.

Three JSON POST routes require the session cookie and current attempt ID. `/practice/privacy` changes permission for personal exports with a revision check. `/practice/export` returns a no-store JSON or CSV attachment assembled in memory. `/practice/delete` erases that session and expires its cookie. All reject extra fields. The browser keeps the permission revision in the current page and sends it on opted-in submissions. Only a matching, enabled revision can save a reason. The [data dictionary](DATA.md) describes withdrawal, deletion and retention limits.

## Practice question boundary

On a newly accepted first prediction the practice transition calls the [tutor](TUTOR.md) with the active sensor ID, review stage and transient first reason. The startup setting selects local rules, fixed general reflection or an experimental classifier. The selector sees only the reason. The question ID and choices share one SQLite commit. The review template resolves the ID from the local bank after that commit. Reload and retry preserve the selection. A keep or revision ends review.

For free practice, only `OPTILEARN_TUTOR=local` loads the [trained classifier](../optilearn/local_tutor.py). The [study store](../optilearn/study_store.py) separately attempts to load the model for the targeted arm regardless of the free-practice setting. The startup loader reads a fixed, size-limited JSON file from the ignored build directory and checks its digest. [Training and evaluation](../optilearn/train_tutor.py) run separately. The web application never learns from submissions. At review, the tutor maps the recommended topic to a reviewed bank entry and stores [bounded metadata](DATA.md) alongside its ID. A missing or rejected model still permits neutral reflection. The saved metadata governs the review label even if a later server uses a different selector.

Selection and resumption reject other tasks, modes and stages before fallback. Practice routes reject query parameters and unrecognised command fields. There is no separate question endpoint. The [developer page generator](../optilearn/tutor_demo.py) uses only fixed examples and writes to standard output.

## Native correctness boundary

The [Makefile](../Makefile) links [sensor.c](../optilearn/sensor.c) with the [C driver](../optilearn/runner.c). The [adapter](../optilearn/native.py) calls the independent Python reference to validate the input and compute the expected transcript. The only executable path resolves from the project directory to `build/sensor-check`. A developer controls the local source tree and build directory. The browser supplies no paths, flags, code, binary choices or readings. The adapter uses an argument list, no shell and closed input. See the [wire format and replay method](MISSIONS.md#native-correctness-checks).

Both pipes share a two-second monotonic deadline with process exit. The adapter reads incrementally, allowing 2,048 bytes of stdout plus one byte to detect overflow. Any stderr, non-zero status, extra bytes, missing data or disagreement fails the check. A live child is killed and reaped on failure. The adapter returns the typed Python comparison only on exact agreement. No child output is rendered.

A trace view checks the three selectable inputs before labelling the view. The first failure switches the entire view to Python simulation with a fixed explanation. Each new render starts fresh, including after a reload. Checks happen outside the SQLite transaction. After preparation the first view reference, engine and any eligible A capture ID attach to the existing action under a second lock. Later renders leave this historical evidence unchanged. The event holds no trace values or timings.

## Benchmark boundary

The developer runs [the separate build and CLI](BENCHMARKS.md). Only this CLI can launch the fixed optimised driver through the bounded process helper. It checks separate storage and native agreement before timing. The driver accepts only A and performs its own full-size preflight. Output is JSON on the CLI, independent of practice sessions.

The [web route](../optilearn/web.py) selects the reviewed capture only for a completed A after native agreement and equal outputs on every selectable example. The [debrief](../optilearn/templates/benchmark.html) renders the sample and a native HTML disclosure. There is no public benchmark report route, compiler invocation or timing request. The capture and source digests keep the hand-written interpretation tied to one reviewed run. The B trace and summary explain the block. No performance data enters SQLite.

## Assessment material

The [bank](../optilearn/assessment.py) exposes immutable, explicitly named learner fields and unordered form membership. Only checked-in [item listings](../optilearn/items/) supply the C text. The [key and scorer](../optilearn/rubric.py) are separate. The synthetic assessment workflow uses the key. The synthetic report checks form membership and carries supplied decision points. No assessment item, score, explanation or assessment state enters the free-practice database. Anyone who has the repository can see lecturer material.

The test-only [C harness](../tests/assessment_runner.c) includes those exact listings and makes a fresh copy of storage for each call. The [Python checks](../tests/test_assessment_native.py) determine which cells follow the source write mathematically and compare both final arrays via the same bounded process helper as practice. No assessment trace or timing is generated. See [reproduction](TESTING.md#assessment-bank) and [scoring boundaries](RUBRIC.md).

## Synthetic simulation

A separate cookie and [SQLite store](../optilearn/study_store.py) identify a local rehearsal. Loading `GET /simulation` sets a cookie without allocating a slot. The first explicit synthetic start persists the [schedule and phase](../optilearn/study.py). The four POST routes accept only their defined JSON body. All return generic validation errors without echoing prose.

| POST under `/simulation/` | Server boundary |
| --- | --- |
| `start` | Require synthetic confirmation and a boolean text permission. Ignore repeated starts for a saved run. |
| `answer` | Require the current opaque step, decision or explicit null and explanation field. Derive the item from the saved schedule. Advance once. No feedback in the response. |
| `practice` | Only inside the assigned sensor phase. Use the shared pair transition, lab view, selector interface and checked examples. Reject personal export permission, reset and client-chosen missions or selectors. |
| `control` | Require the current step. Check the completed pair before immediate assessment. Restrict the clock to waiting and require day 21 before follow-up or explicit absence. Revocation and deletion apply only to this run. |

The assessment template receives one public item and minimal current progress. The practice template, guide, tutor, traces, timing data and model are absent from assessment pages. The browser submits each answer once and reloads the server-owned step. An older step receives 409 and a reload path. Active runs redirect the home page and deny free-practice submissions and downloads in that cookie context. An already open page, another browser or local source access remains outside the protocol boundary.

The [review CLI](../optilearn/review.py) has no web route. See [storage](DATA.md#synthetic-dry-run) and [protocol](RESEARCH.md).

## Lecturer report

The [report](../optilearn/report.py) consumes coded cases. The same function produces server-rendered tables, JSON summaries and command-line results. It checks version membership against the assessment forms and shares final-mark reconciliation with blinded scoring. Decision points are inputs. The report never evaluates text.

Both `GET /report` and `GET /report/example.json` reject active runs. Their only input is a fixed [example](../optilearn/report_examples.py) name. No browser route reads cohort results. The server checks the current synthetic session for the access guard. The [offline analysis command](../optilearn/analysis.py) can instead read a specified synthetic database in one read-only SQLite transaction. It emits aggregates only. No report table, migration, upload, background job or third-party service is required.

## Accessible interaction

The [practice module](../optilearn/static/mission.js) updates the document title and focuses the heading for each saved step. The heading describes progress and the current prompt when present. Trace changes announce the active dependency and result. The full read and write sequence remains available in the trace.

The [simulation module](../optilearn/static/simulation.js) exposes submission controls when their handlers are ready. A [separate status area](../optilearn/templates/simulation_status.html) stays available while the main content is inert. On an uncertain response the recovery link loads the server-owned step. The [assessment template](../optilearn/templates/simulation.html) adds parameter spans for narrow screens. It escapes the supplied code, and browser tests compare the complete text with the versioned listing.
