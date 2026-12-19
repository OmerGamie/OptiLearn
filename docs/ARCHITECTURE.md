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

## Practice question boundary

On a newly accepted first prediction the practice transition calls the [tutor](TUTOR.md) with the active sensor ID, review stage and transient first reason. The startup setting selects local rules, fixed general reflection or an experimental classifier. The selector sees only the reason. The question ID and choices share one SQLite commit. The review template resolves the ID from the local bank after that commit. Reload and retry preserve the selection. A keep or revision ends review.

Only `OPTILEARN_TUTOR=local` loads the [trained classifier](../optilearn/local_tutor.py). The startup loader reads a fixed, size-limited JSON file from the ignored build directory and checks its digest. [Training and evaluation](../optilearn/train_tutor.py) run separately. The web application never learns from submissions. At review, the tutor maps the recommended topic to a reviewed bank entry and stores [bounded metadata](DATA.md) alongside its ID. A missing or rejected model still permits neutral reflection. The saved metadata governs the review label even if a later server uses a different selector.

Selection and resumption reject other tasks, modes and stages before fallback. Practice routes reject query parameters and unrecognised command fields. There is no separate question endpoint. The [developer page generator](../optilearn/tutor_demo.py) uses only fixed examples and writes to standard output.

## Native correctness boundary

The [Makefile](../Makefile) links [sensor.c](../optilearn/sensor.c) with the [C driver](../optilearn/runner.c). The [adapter](../optilearn/native.py) calls the independent Python reference to validate the input and compute the expected transcript. The only executable path resolves from the project directory to `build/sensor-check`. A developer controls the local source tree and build directory. The browser supplies no paths, flags, code, binary choices or readings. The adapter uses an argument list, no shell and closed input. See the [wire format and replay method](MISSIONS.md#native-correctness-checks).

Both pipes share a two-second monotonic deadline with process exit. The adapter reads incrementally, allowing 2,048 bytes of stdout plus one byte to detect overflow. Any stderr, non-zero status, extra bytes, missing data or disagreement fails the check. A live child is killed and reaped on failure. The adapter returns the typed Python comparison only on exact agreement. No child output is rendered.

A trace view checks the three selectable inputs before labelling the view. The first failure switches the entire view to Python simulation with a fixed explanation. Each new render starts fresh, including after a reload. Checks happen outside the SQLite transaction. No result or native status is stored in the attempt.

## Benchmark boundary

The developer runs [the separate build and CLI](BENCHMARKS.md). Only this CLI can launch the fixed optimised driver through the bounded process helper. It checks separate storage and native agreement before timing. The driver accepts only A and performs its own full-size preflight. Output is JSON on the CLI, independent of practice sessions.

The [web route](../optilearn/web.py) selects the reviewed capture only for a completed A after native agreement and equal outputs on every selectable example. The [debrief](../optilearn/templates/benchmark.html) renders the sample and a native HTML disclosure. There is no public report route, compiler invocation or timing request. The capture and source digests keep the hand-written interpretation tied to one reviewed run. The B trace and summary explain the block. No performance data enters SQLite.

## Assessment material

The [bank](../optilearn/assessment.py) exposes immutable, explicitly named learner fields and unordered form membership. Only checked-in [item listings](../optilearn/items/) supply the C text. The [key and scorer](../optilearn/rubric.py) are separate. Neither module is imported by the practice server. No item, score, explanation or assessment state enters the practice database. There is no assessment endpoint. Anyone who has the repository can see lecturer material.

The test-only [C harness](../tests/assessment_runner.c) includes those exact listings and makes a fresh copy of storage for each call. The [Python checks](../tests/test_assessment_native.py) determine which cells follow the source write mathematically and compare both final arrays via the same bounded process helper as practice. No assessment trace or timing is generated. See [reproduction](TESTING.md#assessment-bank) and [scoring boundaries](RUBRIC.md).
