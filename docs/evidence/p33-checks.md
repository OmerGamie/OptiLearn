# P3.3 verification · 20 December 2026

Started with the P3.2 changes on `main` at `415c763`. The 23 named files were committed locally as `63a289c` before P3.3 edits. The tree was then clean, two local commits ahead of `origin/main`. The authoring kit, ledger and handoff remain ignored. All interaction data were synthetic.

Verified on macOS 27.2 (26B123) arm64, Apple Clang 21.0.0, CPython 3.11.4, uv 0.11.13, Playwright 1.66.1 and Chromium Headless Shell 161.0.8219.4. Linux, GNU GCC, physical phones and screen-reader output remain unverified.

## Run record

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
.venv/bin/python -m optilearn.train_tutor > docs/evidence/p33-evaluation.json
cp build/tutor-v1.json build/p33-first-model.json
PYTHONHASHSEED=33 .venv/bin/python -m optilearn.train_tutor > build/p33-repeat.json
cmp build/p33-repeat.json docs/evidence/p33-evaluation.json
cmp build/tutor-v1.json build/p33-first-model.json
.venv/bin/python -m pytest -q tests/test_local_tutor.py tests/test_tutor.py tests/test_store.py
OPTILEARN_CAPTURE=p33 .venv/bin/python -m pytest -q tests/test_local_tutor.py tests/test_mission.py -k local_tutor
.venv/bin/python -m pytest -q
git diff --check
```

| Scope | Observed |
| --- | --- |
| C regressions | Warning-clean practice and assessment builds. 28 assessment tests including 512 C/Python comparisons. 49 tests passed in the sanitiser suite. |
| Model, tutor and persistence | **64 passed** including training, paired metrics, bounds, neutral fallback, selector errors, saved metadata, legacy records and access checks. |
| Model and browser focus | **23 passed** including real local inference, unavailable model, changed server setting and assessment denials. |
| Full suite | **207 passed** with no skips. Original practice, retry, long and empty inputs, stale tabs, replay, traces, native agreement and benchmark checks passed. |
| No existing builds or compiler on PATH | **173 passed, 34 skipped**. Only C-dependent checks skipped. Tests train their own model fixtures. |

## Synthetic evaluation

See the [full paired report](p33-evaluation.json) and [confusion matrices, definitions and limitations](../TUTOR.md#paired-evaluation). No learned parameters or held-out labels were used to change the baseline. Model thresholds and training parameters were fixed before evaluating the held-out groups. Training and evaluation reproduced byte for byte after changing the hash seed. The 29,900-byte local JSON model had SHA-256 `78ed528f6bc2fc11bf414127a6d9768b646b9e7da20aca77251d36c09fd752b0`.

- Training used 48 seed groups and 96 texts. Evaluation used the same 16 reserved groups and 32 texts for both selectors, eight texts per topic. The [independent counts](../../tests/test_local_tutor.py) recomputed the matrices and four-label macro F1 from the actual selected question IDs, including neutral responses as misses.
- The classifier matched 19 labels, missed one with a different targeted question and fell back on 12. Macro F1 was **0.700** with 62.5% targeted coverage. Rules matched nine and fell back on 23. Macro F1 was **0.422** with 28.125% coverage.
- For `p15-first`, the model selected `runtime-v1` instead of `cell-v1` at 0.536 confidence. Only “always” and “inside” had fitted weights. Its paraphrase selected `cell-v1`. These results are limited to synthetic text. No independent educator, learner study or calibrated confidence estimates were involved.

## Live inspection

The default server was started first. After checking rules, blocked requests and keyboard completion, it was stopped and restarted with the trained selector.

```sh
.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
# Stop the first server before starting the second.
OPTILEARN_TUTOR=local .venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

[The lab](http://127.0.0.1:8003/) returned 200. The following ran in another terminal against the second server. Fresh sessions use the practice database and can leave reset rows. Servers were stopped after inspection.

```sh
OPTILEARN_CAPTURE=p33 PYTHONPATH=tests .venv/bin/python - <<'PY'
from test_mission import (sync_playwright, inspect_local_tutor, assert_no_assessment_material,
                          test_initial_payload_is_public_material_only, test_keyboard_guide_memory_and_prediction)
origin = "http://127.0.0.1:8003"
with sync_playwright() as p:
    browser = p.chromium.launch()
    print(browser.version)
    for w,h in [(1440,900),(1024,768),(390,844)]:
        page = browser.new_page(base_url=origin, viewport=dict(width=w,height=h), reduced_motion="reduce")
        bodies = []
        page.on("requestfinished", lambda req: bodies.append(req.response().text()))
        test_initial_payload_is_public_material_only(page,origin)
        inspect_local_tutor(page,w,h)
        for body in bodies:
            assert_no_assessment_material(body)
            assert "tfidf-softmax" not in body and "fallback_reason" not in body
        print(w,h,len(bodies),"responses checked")
        page.close()
    test_keyboard_guide_memory_and_prediction(browser.new_page(base_url=origin))
    browser.close()
PY
```

- [Prediction](p33-prediction-1440.png) disclosed local synthetic training without showing a question. [Desktop](p33-review-1440.png), [tablet](p33-review-1024.png) and [phone](p33-review-390.png) showed one approved question after commitment with readable disclosure and actions. No document overflow was observed. Each viewport had 23 response bodies checked for assessment material and private model fields.
- [Uncertain input](p33-uncertain-390.png) gave general reflection. Covering the label and question in the review heading’s accessible description preserved keyboard focus. Keyboard-only completion and replay passed in both modes. Repeated in headless Chrome 159 against the model server with a disposable profile at 200% zoom. The 1440×900 viewport became 720×450 CSS pixels and document width was 720.
- [B divergence](p33-divergence-1440.png) and [results](p33-results-1024.png) preserved the first choices, a revision and a keep. The existing A-only [captured ratio of 0.98118](p22-checks.md) remains noisy. B stayed blocked. No speedup is established.
- The interface denied every unaided version before inference or fallback. Forged selection and task fields returned 422. The model, corpus and evaluation were inaccessible through the web app. The instruction-like case received neutral reflection. Raw reasons were absent from checked SQLite bytes and logs. Resubmitting different text with the same submission and choices retained the first question, model version, confidence and fallback code.

## Fresh copy

```sh
work=$(mktemp -d /private/tmp/optilearn-p33.XXXXXXXX)
git ls-files -co --exclude-standard -z | tar -cf - --null -T - | tar -xf - -C "$work"
uv sync --directory "$work" --frozen --python 3.11 --offline --cache-dir "$PWD/.uv-cache"
cd "$work"
env PATH="$PWD/.venv/bin" OPTILEARN_TUTOR=local .venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
# After the phone check stop the server.
env PATH="$PWD/.venv/bin" .venv/bin/python -m pytest -q -rs
mkdir -p build
.venv/bin/python -m optilearn.train_tutor > build/repeat.json
cmp build/repeat.json docs/evidence/p33-evaluation.json
shasum -a 256 build/tutor-v1.json
```

With neither model nor C binaries in the copy, the [phone](p33-unavailable-390.png) displayed the unavailable label and a neutral question through reload. Keep reached the labelled Python simulation. A withheld timing. Retraining in that copy reproduced the report and digest. No mandatory P3.3 gate remains open.
