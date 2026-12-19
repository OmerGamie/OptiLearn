# P4.2 verification · 20 December 2026

Before implementation, `main` was at `2a25cce` with the verified P4.1 work. The 25 P4.1 files were committed locally by explicit filename at `0350da3`. The working tree was clean before the dry-run changes. No ignored development handoff, database, reviewer packet or local build entered the commit.

The test environment used macOS 27.2 arm64, Apple Clang 21.0.0, CPython 3.11.4, uv 0.11.13, Playwright 1.66.1, Chromium Headless Shell 161.0.8219.4 and headless Chrome 159. All responses and marks used for testing were synthetic.

## Reproduce

```sh
git status -sb
uv sync --frozen --python 3.11 --cache-dir .uv-cache
uv lock --check --offline --cache-dir .uv-cache
uv pip check --cache-dir .uv-cache
make benchmark
make assessment
make sanitise
.venv/bin/python -m optilearn.train_tutor > build/p42-evaluation.json
cmp build/p42-evaluation.json docs/evidence/p33-evaluation.json
.venv/bin/python -m optilearn.fixtures
.venv/bin/python -m playwright install --only-shell chromium
OPTILEARN_CAPTURE=p42 .venv/bin/python -m pytest -q tests/test_study.py tests/test_simulation.py
.venv/bin/python -m pytest -q
git diff --check
```

| Scope | Observed |
| --- | --- |
| Dependencies and builds | Lock and dependency checks passed. Native practice, optimised benchmark and item harness built. Training reproduced the P3.3 report byte for byte. The P4.1 fixtures generated locally. |
| Native checks | 28 assessment checks including 512 C/Python comparisons passed. The ASan and UBSan suite passed all 49 checks. |
| Study checks | **19 passed** comprising 14 protocol and marking cases and five real browser and HTTP cases. |
| Full suite | **262 passed**. Includes long text, initial payload, slow and lost responses, keyboard practice, retries, SQLite migration, personal exports, deletion, unaided isolation and native regressions. |
| No previous build, data or compiler | **228 passed, 34 skipped**. Only native-dependent tests skipped. |

## Live synthetic walkthrough

```sh
.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

Opened [free practice](http://127.0.0.1:8003/) and checked the default rules notice. Opened [the simulation](http://127.0.0.1:8003/simulation) in four disposable browser contexts. The same [walk function](../../tests/test_simulation.py) exercised the real server and trained model. Each run used eight distinct assessment versions, two practice prompts, a keep on A and a revision on B. The first two slots exercised opposite conditions and both form orders.

| View | Assigned practice | Immediate → simulated day 21 | Result |
| --- | --- | --- | --- |
| 1440×900 | Experimental local | X → Y | Completed |
| 1024×768 | General | Y → X | Completed |
| 390×844 | Experimental local | Y → X | Completed |
| 1440×900 at 200% zoom | General | X → Y | Keyboard-only completion at 720×450 CSS pixels |

The keyboard pass used a disposable Chrome profile with default partition zoom set to 200%. Document width measured 720 CSS pixels. Saved state matched the allocation through all items. Repeating start with a different permission after completion left each run unchanged. Each recorded 21 ordered events, including the optional day 20 visit. The final server log contained 92 POST requests and none of the checked practice, assessment or rule text markers. The local server was stopped after inspection.

- [Desktop baseline](p42-baseline-1440.png) and [phone delayed item](p42-delayed-390.png) showed only one item. The missing-choice control initially used a single narrow column. Giving the choices three explicit columns let the final option span the row. Both views were recaptured and checked.
- The [practice prediction](p42-prediction-1440.png) used the same C listing in both missions. The experimental condition selected the cell question twice on the authored pointer example. General reflection showed the fixed question twice. All four native checks per run matched. Only A referenced the historical demo. B remained blocked at [first divergence](p42-divergence-1440.png). The [practice summary](p42-results-1024.png) retained first and final choices.
- The [simulated clock](p42-clock-1024.png) withheld entry at day 20 even after reload. The follow-up delivered the unused transfer form before the familiar pair. A separate test closed the run as missed with four earlier responses and no fabricated delayed rows.

## Boundary and review checks

[Protocol tests](../../tests/test_study.py) checked four complete allocation blocks, six simultaneous starts on one session, stable assignment after reopening SQLite, stale requests, unavailable models, early access, deletion, opt-out and reviewer records. [Browser tests](../../tests/test_simulation.py) checked assignment and field injection, cross-mode practice requests, duplicate submission, text omission and unrelated free-practice state. Tutor invocation during unaided work fails the tests. Rejected commands never unlock an item.

```sh
.venv/bin/python -m optilearn.review export one > build/p42-one.json
.venv/bin/python -m optilearn.review export two > build/p42-two.json
.venv/bin/python -m optilearn.review import one < build/p42-marks-one.json
.venv/bin/python -m optilearn.review import two < build/p42-marks-two.json
.venv/bin/python -m optilearn.review import consensus < build/p42-marks-consensus.json
```

The two local packets had 32 matching records, each limited to code, public item and invented explanation. Following the [batch format](../RESEARCH.md#blinded-review-rehearsal), the first code received deliberately different synthetic dependency marks and matching zero justification marks. The disagreement stayed pending with no total. A resolution preserved both original rows and finalised the disputed criterion. No human reviewer took part. All generated packets and marks remain ignored.

## Source-only fallback

```sh
work=$(mktemp -d /private/tmp/optilearn-p42.XXXXXXXX)
git ls-files -co --exclude-standard -z | tar -cf - --null -T - | tar -xf - -C "$work"
uv sync --directory "$work" --frozen --python 3.11 --offline --cache-dir "$PWD/.uv-cache"
cd "$work"
env PATH="$PWD/.venv/bin" .venv/bin/python -m pytest -q -rs
```

The copy began without a trained model. The absent-model test kept the targeted assignment with explicit neutral fallback. Browser tests train a separate fixture for the two-condition walkthrough. No mandatory gate remains open. Linux, GNU GCC, physical devices, screen readers, human marking reliability and learning outcomes remain unverified. The noisy 0.98118 capture establishes no speedup.
