# P3.1 assessment verification · 20 December 2026

The starting checkout was clean on `main` at `928ecc5f76e13743b34086a108fa1886a3f1fd14`, matching the local `origin/main`. The merge contained P2.1 and P2.2. `git diff --stat 277a1be HEAD` was empty. No pending P2.2 changes needed moving. All inputs were synthetic. No independent educator has reviewed the bank.

Observed on macOS 27.2 (26B123) arm64, Apple Clang 21.0.0, CPython 3.11.4, uv 0.11.13, Playwright 1.66.1 and Chromium Headless Shell 161.0.8219.4. Linux, GNU GCC, physical phones and screen-reader output remain unverified.

## Run record

```sh
git status --short --branch
git log -5 --oneline --graph
git diff --stat 277a1be HEAD
sw_vers
uname -sm
cc --version
uv --version
uv sync --frozen --python 3.11 --cache-dir .uv-cache
uv lock --check --offline --cache-dir .uv-cache
uv pip check --cache-dir .uv-cache
.venv/bin/python -V
.venv/bin/python -m playwright --version
.venv/bin/python -m playwright install --only-shell chromium
make benchmark
make assessment
make sanitise
.venv/bin/python -m pytest -q
git diff --check
```

| Check | Observed |
| --- | --- |
| Locked environment and builds | Compatible dependencies. C11 builds clean with warnings as errors. |
| [Bank and scoring](../../tests/test_assessment.py) and [source checks](../../tests/test_assessment_native.py) | **28 passed**. All eight keyed decisions and hand calculations agreed. Both constant strategies were capped at 5/6 on each pair. Missing, pending, partial and zero scores remained distinct. |
| Sanitised builds | **49 passed** under ASan and UBSan, comprising 32 practice runner tests and 17 assessment tests, including eight Python arithmetic cases. No diagnostics. |
| Full suite | **131 passed**, no skips. Includes persistence, rehearsal interactions, error paths, native checks, captured and live benchmark validation, and learner isolation. |

### What the native comparisons establish

Each of the eight versions ran 64 cases through both variants. One was the [lecturer example](../CURRICULUM.md#lecturer-key-and-worked-checks). For each length 0–8 the others used zeros, 99s, increasing values and four seeded vectors (20261220). These are **512 comparisons**, including repeated boundary inputs. Each C call starts with independent copies and rebinds the source after copying. The harness rejects unknown IDs, missing required scalars, excessive lengths and malformed numbers.

The independent Python calculation uses the original position of the source and the set of indices visited after its store. It never calls the practice simulator or uses a verdict to generate values. Both complete arrays matched byte for byte, including empty arrays, with a two-second deadline and 2,048-byte output cap per valid invocation. These finite checks complement the all-input invariants and concrete counterexamples. They do not establish equal difficulty or teaching effectiveness.

The following comparison also matched every documented key, initial input and output pair to the checked examples.

```sh
PYTHONPATH=tests .venv/bin/python - <<'PY'
from pathlib import Path
from test_assessment_native import EXAMPLES, KEY
def array(values):
    return str(list(values)).replace(" ", "")
notes = Path("docs/CURRICULUM.md").read_text().splitlines()
for item, (start, scalar, left, right) in EXAMPLES.items():
    row, = (line for line in notes if line.startswith(f"| [{item}]"))
    assert f"| {KEY[item]} | {array(start)}" in row
    if scalar is not None:
        assert f" {scalar} |" in row
    assert f"| {array(left)} / {array(right)} |" in row
    print(item, KEY[item], left, right)
PY
```

### Live browser and isolation

```sh
.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

[The lab](http://127.0.0.1:8003/) returned HTTP 200. The following ran from the project root in a second terminal. The live rehearsal uses the ordinary local practice database, with fresh browser sessions and replay at the end. The server was stopped after inspection.

```sh
OPTILEARN_CAPTURE=p31 PYTHONPATH=tests .venv/bin/python - <<'PY'
from test_mission import (sync_playwright, test_benchmark_view, test_assessment_material_is_private,
                          test_initial_payload_is_public_material_only, assert_no_assessment_material)
origin = "http://127.0.0.1:8003"
with sync_playwright() as p:
    browser = p.chromium.launch()
    print(browser.version)
    for w, h in [(1440,900), (1024,768), (390,844)]:
        page = browser.new_page(base_url=origin, reduced_motion="reduce")
        page.set_viewport_size(dict(width=w, height=h))
        responses = []
        page.on("requestfinished", lambda req: responses.append(req.response().text()))
        test_initial_payload_is_public_material_only(page, origin)
        test_assessment_material_is_private(page)
        test_benchmark_view(page, w, h)
        for response in responses:
            assert_no_assessment_material(response)
        print(w, h, len(responses), "responses checked")
        page.close()
    browser.close()
PY
```

- Inspected the unselected [prediction](p31-prediction-1440.png) and B's [first difference](p31-divergence-1440.png) at 1440×900, [results](p31-results-1024.png) at 1024×768 and the [one-reading block](p31-blocked-390.png) at 390×844. The phone stacked the code, memory, trace and action. Both values and the timing block were readable. No document overflow was observed.
- Inspected 28 page response bodies per viewport for bank identifiers, titles and questions. No matches. Lecturer notes, keys, item source and guessed assessment paths returned 404. An injected item field returned 422. The learner item schema contains only the version ID, title, inputs, storage, listing, question and choices. The server imports neither the bank nor its key. These checks cover the web boundary. Source access reveals lecturer material.
- The suite also exercised slow and lost responses, long and blank text, stale tabs, SQLite resume, private text clearing, protected first choices, keep or one revision, accessible empty and non-empty traces and atomic replay. Checked A retained the noisy [20-pair capture](p22-checks.md) with ratio 0.98118. No speedup is established. B stayed blocked even when outputs matched.
- With a temporary database and disposable profile in installed headless Chrome 159, 200% default zoom changed 1440×900 to 720×450 CSS pixels. Document width was 720. The keyboard-only pair including revision, trace announcements, the compiler disclosure and replay passed at this zoom.

The sandbox stalled the initial Playwright install check and denied loopback binding. Approved local retries succeeded and the stalled installer was stopped. An early capture script tried to read discarded response bodies after navigation. Reading on request completion fixed the check for all three views.

### Source copy and fallback

A fresh temporary copy of Git-visible files excluded build products, environments, databases and local guidance. Without a compiler on PATH or any build, **97 passed, 34 native checks skipped** (23 sensor, two benchmark, nine assessment). The labelled Python simulation remained available without timing. Repeating the source copy step to include updated documentation and building both targets gave **28 assessment checks passed** and **131 passed** in the full suite.

```sh
work=$(mktemp -d /private/tmp/optilearn-p31.XXXXXXXX)
git ls-files -co --exclude-standard -z | tar -cf - --null -T - | tar -xf - -C "$work"
uv sync --directory "$work" --frozen --python 3.11 --offline --cache-dir "$PWD/.uv-cache"
cd "$work"
env PATH="$PWD/.venv/bin" .venv/bin/python -m pytest -q -rs
make benchmark
make assessment
.venv/bin/python -m pytest -q
```

No mandatory P3.1 gate remains open. The [rubric](../RUBRIC.md) sets a completeness rule and review plan. No research workflow was run.
