# Local practice lab

[FastAPI](../optilearn/web.py) serves the current practice step at `GET /`, accepts a typed JSON command at `POST /practice` and mounts only [local assets](../optilearn/static/) under `/static`. The server chooses the [mission, contract and inputs](../optilearn/missions.py). Pygments escapes the fixed [C listing](../optilearn/sensor.c) once for both missions. Only its token markup bypasses Jinja escaping. No compiler runs.

## Practice transitions

| Current step | Accepted action | Returned view |
| --- | --- | --- |
| Predict | `predict` with a submission ID, decision, speed, confidence and reason | First answer and a general reflection question |
| Review | `keep` or one `revise` with the same fields as a prediction | Python reference trace and saved predictions |
| Trace A | `finish` | Debrief with invariant and performance limitations |
| Debrief A | `next` | New B prediction with its own attempt ID |
| Trace B | `finish` | Both decisions, feedback and rule prompt |
| Pair review | `reflect` with a non-blank rule | Completed pair with a transient rule |
| After the first A prediction | `reset` for the active attempt | Empty A prediction with a new ID, B removed |

[Practice rules](../optilearn/practice.py) derive the step from immutable typed state. The [SQLite store](../optilearn/store.py) locks both missions in one write transaction. The presence of B selects it as current. No client mission selector is trusted. A repeated advance from the same completed A returns the current B without replacing it. Submission retries with the same ID and choices, repeated keep, finish, reflection completion and the most recent reset are idempotent. Conflicting choices, stale IDs and skipped steps receive HTTP 409. Malformed commands receive 422 without echoing input.

The server commits before rendering the [lab fragment](../optilearn/templates/lab.html). Only a finalised decision triggers the [Python simulation](../optilearn/reference.py) for that mission. The [trace](../optilearn/templates/trace.html) renders three bounded examples from independent runs. Native radio groups select the example and index locally. A status region announces the current reads, writes and outputs. The [pair summary](../optilearn/templates/results.html) uses fresh comparisons of the main input and explains the contracts. See [mission notes](MISSIONS.md).

[Browser code](../optilearn/static/mission.js) activates controls, blocks duplicate submissions during a save, restores focus and keeps temporary reasons keyed by attempt and revision. The response policy restricts resources to this origin and prevents native form navigation. Reload renders the saved step. A restored history entry requests fresh state. See [local data handling](DATA.md).
