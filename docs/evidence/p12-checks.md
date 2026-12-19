# P1.2 verification · 19 December 2026

Mission A ran from an unanswered prediction through a saved first response, reflection, keep or revision, trace, debrief and fresh replay. All examples below use authored synthetic inputs.

## Captures

| Viewport | Prediction | Trace and debrief |
| --- | --- | --- |
| 1440×900 | [Desktop](p12-1440.png) | [Desktop result](p12-debrief-1440.png) |
| 1024×768 | [Tablet](p12-1024.png) | [Tablet result](p12-debrief-1024.png) |
| 390×844 | [Phone](p12-390.png) | [Phone result](p12-debrief-390.png) |

The phone and result images include content below the fold. Both desktop widths showed the full confirm button. The phone stacks code, memory, trace when available and the decision. Both simulated runs wrote 4, 5 and 6. No index diverged. The explanation depends on the separate stable factor.

## Reproduction

macOS 27.2 (26B123), arm64, CPython 3.11.4, uv 0.11.13, Playwright 1.66.1 and Chromium Headless Shell 161.0.8219.4. Dependencies stayed on the [existing lock](../../uv.lock).

| Command or check | Observed result |
| --- | --- |
| `git status --short --branch` | The project has no Git metadata. The previous [P1.1 record](p11-checks.md) matched the initial app and all 34 tests passed before edits. |
| `uv sync --frozen --python 3.11 --cache-dir .uv-cache`, `uv lock --check --offline --cache-dir .uv-cache`, `uv pip check --cache-dir .uv-cache` | Frozen sync succeeded, lock current, 23 installed packages compatible. |
| `.venv/bin/python -m playwright install --only-shell chromium` | Matching local browser available. |
| `.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8001` | Port 8000 was occupied. Chromium loaded the loopback root with HTTP 200 and completed the revision path at all three targets and 320×568. |
| `.venv/bin/python -m pytest -q` | 44 passed, comprising 24 reference cases, one store concurrency and restart case and 19 browser or HTTP cases. |
| `OPTILEARN_CAPTURE=1 .venv/bin/python -m pytest -q --tb=short` | 44 passed, six images above. |
| `env PATH="$PWD/.venv/bin" .venv/bin/python -m pytest -q` | 44 passed without a compiler on PATH. No C was executed or timed. |

## Observations

- A keyboard-only run opened and closed the pointer guide, read the headers and memory, predicted, revised, inspected the three iterations, finished and reset. The first decision, speed, confidence and temporary reason stayed unchanged during revision. A separate run kept the first response.
- Empty fields and whitespace were rejected. A 500-character synthetic explanation containing markup rendered as literal text. An interrupted save after commit retried without a duplicate. Double clicks, reload, Back after navigating away, another tab, a separate cookie context, out-of-order actions and replay were exercised. The initial response contained no solution. The trace appeared only after keep or revision.
- A pair of concurrent writes produced exactly one first answer. Reopening the store recovered it. A synthetic text marker was absent from the database and returned HTML. The reload view retained the choices and reported that the reason was cleared.
- Installed headless Chrome 159 with a temporary profile at 200% zoom reflowed 1440×900 to 720×450 CSS pixels. The page width stayed at 720 through prediction, keep, trace, debrief and replay. A direct viewport capture showed the selected controls and action. The first screenshot method returned a blank image at this zoom.
- Browser tests used reduced motion and temporary databases. A missing script offered reload. Holding a script or POST delayed the controls or displayed save status.

## Recovery and limits

The sandbox blocked Chromium and the Uvicorn bind. The browser installer stalled in the sandbox. Permitted local retries succeeded. Early test runs exposed a numeric CSS selector error, an unsuitable single-page browser fixture and a race with the reset response in a test helper. The corrected tests wait for the new prediction form. The phone trace was moved after the code and memory. No mandatory P1.2 check remains failing.

Linux, Safari, Firefox, physical devices and screen-reader behaviour remain unverified. This exercise uses a single fixed example. Mission B remains reference-only. The simulation gives no native or performance evidence. Reasons cannot be recovered after reload. See [data handling](../DATA.md).

## Source-only reproduction

Using temporary Git metadata outside the project, `git ls-files --others --exclude-standard` listed 40 files. `git check-ignore` confirmed 23 exclusions, including the 15 prompt files, local briefs and handoffs, the design image, a database, a sample environment file and a report path. Relative Markdown links in the included files resolved. In a temporary copy containing only the listed files, `uv sync --offline --frozen --python 3.11 --cache-dir "$CACHE"` with the existing uv cache and `.venv/bin/python -m pytest -q` passed all 44 tests using the installed Chromium. No project Git history or remote was created.
