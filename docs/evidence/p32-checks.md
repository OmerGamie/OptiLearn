# P3.2 practice questions · 20 December 2026

Started on clean `main` at `415c763`, one local commit ahead of `origin/main` at `928ecc5`. The P3.1 changes were already committed. The bank, rubric, sensor listing, native sources and captured timing data remain unchanged. All browser inputs were synthetic.

Verified on macOS 27.2 (26B123) arm64 with Apple Clang 21.0.0, CPython 3.11.4, uv 0.11.13, Playwright 1.66.1 and Chromium Headless Shell 161.0.8219.4. Linux, GNU GCC, physical phones and screen-reader output remain unverified.

## Commands and outcomes

```sh
git status --short --branch
git log -2 --oneline
sw_vers
uname -sm
cc --version
uv --version
uv sync --frozen --python 3.11 --cache-dir .uv-cache
.venv/bin/python -V
.venv/bin/python -m playwright --version
make benchmark
make assessment
make sanitise
.venv/bin/python -m playwright install --only-shell chromium
.venv/bin/python -m optilearn.tutor_demo > build/tutor.html
OPTILEARN_CAPTURE=p32 .venv/bin/python -m pytest -q tests/test_tutor.py tests/test_mission.py -k tutor
.venv/bin/python -m pytest -q
git diff --check
```

| Check | Observed result |
| --- | --- |
| Native regressions | Warning-clean builds. 28 assessment checks passed with 512 C/Python comparisons. 49 tests passed in the ASan and UBSan suite. |
| [Focused checks](../../tests/test_tutor.py) including [Chromium](../../tests/test_mission.py) | **53 passed**. Includes both selectors, all six wordings, empty and short text, ambiguity, contradictions, instruction cues, unavailable topics, draft exclusion, failure, retries and older SQLite rows. |
| Full suite | **184 passed** with no skips. Includes protected first choices, single keep or revision, reload, stale tabs, transient text, blank and long reasons, slow and dropped replies, accessible traces, native agreement, replay, captured and fresh benchmark checks. |
| Source-only fallback | **150 passed, 34 skipped** without a compiler on PATH or native builds. The skipped tests required C. Python simulation stayed labelled and timing stayed unavailable. |

The first focused run expected a missing static resource to return 404 on POST. The static mount returned 405 before file lookup. The first full run found that an older test still looked for the lab on a rejected URL. It now checks the 422 and opens the ordinary lab separately. Both tests still check the absence of disclosure. Reruns above passed.

## Question and assessment boundaries

- One new prediction selected one question. A retry with changed text, reload, reopening with a different selector, revision and duplicate revision left that choice intact. A conflicting keep failed. Reset cleared the question. The DB contained neither synthetic reason. A selector exception returned neutral reflection without losing the first answer.
- Both the selection and resume interfaces denied all eight assessment versions, non-practice modes and other stages. This included empty input. No denial ran the test selector. Direct HTTP attempts to request prompts, change task, mode or selector, access diagnostics or inject a question ID failed with no question. The assessment schema still exposes only learner fields.
- The [six questions](../TUTOR.md) were checked for absence of a verdict, output, counterexample, speed conclusion or full solution. Only a selected question appears during review. The reason stays in browser memory as plain text. The server returns no raw reason or match label. Assessment decision points, pending human ratings and missing decisions were unchanged after exercising the selectors. A synthetic wrong prediction on A remained visible through a correct revision. B kept its initial answer.
- A checked A debrief retained the [noisy ratio of 0.98118](p22-checks.md). B stayed blocked even for one matching reading. No speedup is established.

## Rendered checks

```sh
.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

[The lab](http://127.0.0.1:8003/) returned 200. The following ran from another terminal with the local server running. It used fresh sessions in the normal local practice database. The server was stopped afterwards.

```sh
OPTILEARN_CAPTURE=p32 PYTHONPATH=tests .venv/bin/python - <<'PY'
from pathlib import Path
from test_mission import (sync_playwright, test_tutor_practice, test_tutor_assessment_requests_denied,
                          assert_no_assessment_material, test_initial_payload_is_public_material_only,
                          check_width, test_keyboard_guide_memory_and_prediction)
origin = "http://127.0.0.1:8003"
with sync_playwright() as p:
    browser = p.chromium.launch()
    print(browser.version)
    for w,h in [(1440,900),(1024,768),(390,844)]:
        page = browser.new_page(base_url=origin, viewport=dict(width=w,height=h), reduced_motion="reduce")
        replies = []
        page.on("requestfinished", lambda req: replies.append(req.response().text()))
        test_initial_payload_is_public_material_only(page,origin)
        test_tutor_practice(page,w,h)
        for body in replies:
            assert_no_assessment_material(body)
        print(w,h,len(replies),"bodies checked")
        page.goto(Path("build/tutor.html").resolve().as_uri())
        assert page.locator("tbody tr").count() == 9
        check_width(page)
        page.screenshot(path=f"build/tutor-{w}.png", full_page=True)
        page.close()
    test_tutor_assessment_requests_denied(browser.new_page(base_url=origin))
    test_keyboard_guide_memory_and_prediction(browser.new_page(base_url=origin))
    browser.close()
PY
```

- Reviewed the [prediction](p32-prediction-1440.png), [1440×900 review](p32-review-1440.png), [1024×768 review](p32-review-1024.png) and [390×844 review](p32-review-390.png). Code and memory preceded the question on the phone. The prompt, first response and both actions were legible with no document overflow. Each size returned 23 checked browser response bodies without assessment material.
- Checked [first difference](p32-divergence-1440.png) at index 1 and the [pair result](p32-results-1024.png). The instruction-like synthetic text in the B capture is a learner input displayed locally. It led to the neutral question and no early solution.
- Inspected the [standalone diagnostic](p32-diagnostic-1024.png) including the narrow layout. All nine fixed examples rendered. The browser test observed only the local file request. The generator rejected arguments. A separate launch with `OPTILEARN_TUTOR=general`, temporary SQLite and a fresh 390×844 page showed the fixed question for a pointer cue, kept it on reload and reached the trace on keep.
- Keyboard-only completion included the guide, revision, keeping B, example and index changes, empty input, disclosure, pair results and replay. Repeated in headless Chrome 159 with a disposable profile at 200% default zoom. From 1440×900 the viewport measured 720×450 CSS pixels with document width 720.

## Reproduce the compiler-free check

```sh
work=$(mktemp -d /private/tmp/optilearn-p32.XXXXXXXX)
git ls-files -co --exclude-standard -z | tar -cf - --null -T - | tar -xf - -C "$work"
uv sync --directory "$work" --frozen --python 3.11 --offline --cache-dir "$PWD/.uv-cache"
cd "$work"
env PATH="$PWD/.venv/bin" .venv/bin/python -m pytest -q -rs
```

No P3.2 gate remains open. The diagnostic examples illustrate deterministic behaviour. No independent educator has reviewed the bank. No model was trained, no learners were enrolled and no learning effect or selector accuracy was measured.
