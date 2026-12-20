# P4.3 verification · 20 December 2026

The tree started clean on `main` at `3587149` with P4.2 committed locally after P4.1 at `0350da3`. The report uses [invented fixtures](../../optilearn/report_examples.py) separate from the four saved rehearsals and test marks. No local rehearsal data or review packets went into these examples.

Tested on macOS 27.2 arm64 with Apple Clang 21.0.0, CPython 3.11.4, uv 0.11.13, Playwright 1.66.1, Chromium Headless Shell 161.0.8219.4 and Chrome 159. Linux and GNU GCC remain unverified.

## Commands and outcomes

```sh
git status -sb
uv sync --frozen --python 3.11 --cache-dir .uv-cache
uv lock --check --offline --cache-dir .uv-cache
uv pip check --cache-dir .uv-cache
make benchmark
make assessment
make sanitise
.venv/bin/python -m optilearn.train_tutor > build/p43-evaluation.json
cmp build/p43-evaluation.json docs/evidence/p33-evaluation.json
.venv/bin/python -m optilearn.fixtures
.venv/bin/python -m playwright install --only-shell chromium
.venv/bin/python -m optilearn.analysis > build/p43.json
.venv/bin/python -m optilearn.analysis --replay < build/p43.json | cmp - build/p43.json
cmp build/p43.json docs/evidence/p43-synthetic-mixed.json
.venv/bin/python -m pytest -q tests/test_report.py tests/test_report_browser.py
.venv/bin/python -m pytest -q
git diff --check
```

| Scope | Observed |
| --- | --- |
| Setup | Frozen environment, dependency checks, benchmark builds, training and fixture generation passed. Training output matched the P3.3 evaluation byte for byte. |
| Native checks | 28 assessment tests including 512 C/Python comparisons. All 49 sanitiser tests passed under ASan and UBSan. |
| Report | 23 analysis and 9 browser tests passed. Cases include incomplete work on either task, substitutions, missing visits, exclusions, original versus reconciled ratings and undefined statistics. |
| Full suite | **294 passed** including practice, retries, privacy controls, exports, assessment isolation and the synthetic protocol. |
| Unbuilt copy | **260 passed, 34 skipped**. The skips cover nine native assessment checks, two benchmark checks and 23 native practice checks. |

For the unbuilt check, copied tracked and non-ignored new files to a fresh temporary directory. Installed with `uv sync --directory "$work" --frozen --python 3.11 --offline --cache-dir "$PWD/.uv-cache"` from the project root. Inside the copy ran `env PATH="$PWD/.venv/bin" .venv/bin/python -m pytest -q -rs`. No prior build, model, database or compiler was available to that run.

## Hand calculation for the mixed example

Use the [synthetic download](p43-synthetic-mixed.json) in array order. X and Y refer to the delayed form. Each total adds one decision point at most and two supplied binary marks. Slot 3 uses an explicit resolution on the first task. No missing marks receive a zero.

| Fictional row | Assignment | Form | Task totals | Learner mean or first exclusion |
| --- | --- | --- | --- | --- |
| 1 | AI-selected | Y | 3 and 1 | 2 |
| 2 | General | X | 2 and 2 | 2 |
| 3 | AI-selected | X | 2 and 3 | 2.5 |
| 4 | General | Y | 0 and 3 | 1.5 |
| 5 | AI-selected | X | Neither | Missed visit |
| 6 | General | Y | Neither final | Text unavailable |
| 7 | General | X | Unresolved and 0 | Disputed justification |
| 8 | AI-selected | Y | Only one submitted | Partial pair |

- Four of eight qualify. Each arm has two complete pairs out of four, one per delayed form. The means are (2 + 2.5) / 2 = **2.25** and (2 + 1.5) / 2 = **1.75**. The arithmetic difference is +0.50. At the two extremes for excluded learners, the full-arm means range from 1.125 to 2.625 and 0.875 to 2.375.
- The delayed decisions alone give 4/5 and 6/8, or 10/13 answered out of 16 planned. The missed visit accounts for two missing choices and the partial visit for one. Each arm has eight baseline opportunities. A blank gives the AI-selected arm 3/7 there. Both arms have 4/8 immediate. Familiar probes give 2/4 and 4/8.
- Practice in each group starts at 4/8 with four keeps and four revisions. Three and one revisions respectively change the decision, giving 7/8 and 5/8. Mean confidence in both groups moves from (3 + 2) / 2 = 2.5 to (3 + 4) / 2 = 3.5.
- Of 57 submitted unaided tasks, ten have both original reviews. Dependency pairs (00, 01, 10, 11) count (3, 1, 0, 6). Chance agreement is (6 × 7 + 4 × 3) / 100 = 0.54. Kappa is (0.90 − 0.54) / 0.46 = **0.783** rounded. Justification counts (4, 0, 1, 5) give chance 0.50 and kappa **0.800**. Each has 9/10 raw agreement. Reconciliation leaves both original counts intact.

These invented figures test [the analysis rules](../RESEARCH.md#reading-the-synthetic-report). They establish no learning, retention, prompt advantage or real reviewer reliability.

## Live checks

Started `.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003`. Followed the practice footer from [home](http://127.0.0.1:8003/) to [the report](http://127.0.0.1:8003/report) in Chromium. Visually inspected [1440×900](p43-mixed-1440.png), [1024×768 with both disclosures open](p43-mixed-1024.png) and [390×844](p43-mixed-390.png). The mixed download matched the CLI bytes at each size. A temporary Chrome profile at 200% zoom gave 720 CSS pixels at 1440×900. Tab reached the cohort links, download and both disclosures. Enter opened each without horizontal overflow. Stopped the server after inspection.

An early live request returned 422 because the report imported a name also used for practice examples. Distinct names fixed the route. Phone inspection caught split words and inherited block styling on inline totals. Updated table wrapping and number placement and inspected fresh captures. Four initial download assertions flagged an ambiguous exclusion field named `decision`. Renamed the count to `missing_decision` and repeated the comparisons.

Automated checks also cover 320px width, table captions and header scope, focus outlines, active-run denial, invalid sources, blank and zero scores, all four downloads and replay after replacing a supplied summary. A disposable study file verified read-only aggregation, pending marks, revocation, withdrawal and absence of raw text or identifiers. This is a focused report check. No screen-reader user evaluation or independent educator review has occurred.
