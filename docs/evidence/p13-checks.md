# P1.3 verification · 19 December 2026

The standalone pair ran on macOS 27.2 (26B123), arm64, CPython 3.11.4, uv 0.11.13, Playwright 1.66.1 and Chromium Headless Shell 161.0.8219.4. All examples and responses in the captures are synthetic.

## Rendered evidence

| Viewport | A prediction | B prediction | First difference | Pair results |
| --- | --- | --- | --- | --- |
| 1440×900 | [A](p13-prediction-1440.png) | [B](p13-shared-1440.png) | [Index 1](p13-divergence-1440.png) | [Results](p13-results-1440.png) |
| 1024×768 | [A](p13-prediction-1024.png) | [B](p13-shared-1024.png) | [Index 1](p13-divergence-1024.png) | [Results](p13-results-1024.png) |
| 390×844 | [A](p13-prediction-390.png) | [B](p13-shared-390.png) | [Index 1](p13-divergence-390.png) | [Results](p13-results-390.png) |

Full-page captures include material below the fold. At desktop widths the trace and decision sit side by side. At phone width the trace follows the code and memory. The final arrays use separate lines on small screens so each stays together. The differing operands and outputs are highlighted and identified in words.

## Checks

| Command or check | Observed result |
| --- | --- |
| `git status --short --branch` | No project Git metadata. The previous [P1.2 evidence](p12-checks.md) and all 44 tests were checked before edits. |
| `uv sync --frozen --python 3.11 --cache-dir .uv-cache`, `uv lock --check --offline --cache-dir .uv-cache`, `uv pip check --cache-dir .uv-cache` | Existing lock current, 23 installed packages compatible. |
| `.venv/bin/python -m playwright install --only-shell chromium` | Matching browser available. |
| `.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8002` | HTTP 200 at [the local lab](http://127.0.0.1:8002/). Fresh Playwright context completed both missions. |
| `.venv/bin/python -m pytest -q` | 52 passed. 24 Python reference cases, two SQLite cases and 26 browser or HTTP cases. |
| `OPTILEARN_CAPTURE=1 .venv/bin/python -m pytest -q --tb=short` | 52 passed, twelve P1.3 images above. Prior evidence retained. |
| `env PATH="$PWD/.venv/bin" .venv/bin/python -m pytest -q` | 52 passed with compiler tools absent from PATH. |

A temporary source-only copy contained 56 files from the app, tests, reviewer documentation, evidence and root setup files, excluding local authoring materials, data and environments. All relative Markdown file links resolved there. Using the existing cache with `uv sync --offline --frozen --python 3.11 --cache-dir "$CACHE"` and the installed browser, `.venv/bin/python -m pytest -q` passed all 52 tests in that copy.

## What the checks established

- The listing matched the checked-in C source across A and B. No trace or verdict appeared in either prediction or review response. For A, both runs gave `[4, 5, 6]`. For B, writing 4 to index 0 changed the original’s next addend to 4. Index 1 gave 7 versus 5. The final arrays were `[4, 7, 8]` and `[4, 5, 6]`. A single reading gave `[4]` twice because there was no later read. Empty input yielded no steps or loads.
- Keyboard-only completion covered the guide, code, memory, revision, keep, both radio groups, result disclosures, rule entry and replay. Arrow keys changed the visible iteration and status text. Correct and incorrect decisions received distinct written feedback. Checks also covered 320×568 and 720×450, reduced motion, long text, markup, blank fields, a delayed request, dropped response, duplicate actions, stale tabs, Back and reload.
- The store reopened an A record in the P1.2 format and resumed B. Repeated advance preserved B. Stale A resets were rejected. Pair reset removed B and created a fresh A. The rule and reasons cleared on reload. Synthetic markers were absent from the saved database and server responses.
- With a temporary profile in installed headless Chrome 159.0.8154.108 at 200% browser zoom, a 1440×900 viewport reflowed to 720×450 CSS pixels. The document width remained 720 through both predictions, traces, results and replay. A direct viewport capture showed B’s selected index and reads.

## Timing and limitations

The [paced script](../../tests/walkthrough.py) ran with `.venv/bin/python tests/walkthrough.py 8002`. Starting with a fresh browser, it reached B at 70.9 seconds, compared the one-reading match at 97.3, reached the first difference at 114.4, reviewed the rule at 153.7 and returned to fresh A at 159.8. A second run after polishing the summary and phone layout reached the rule at 153.4 seconds and reset at 159.4. Scheduled reading pauses and 130 ms per typed character model the [demo script](../../README.md#three-minute-standalone-demo). This is a feasibility check. No learner participated and individual completion times are unknown.

The sandbox blocked browser launch and loopback binding, and the installer stalled. Approved local retries succeeded. A numeric selector in the temporary zoom script needed quoting. The first zoom screenshot was offset, so a direct viewport capture was used. No mandatory check remains failing. Linux, Firefox, Safari, physical devices and screen-reader output remain unverified. This slice provides Python simulation only. It neither executes C nor measures performance.
