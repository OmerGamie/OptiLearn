# P5.1 design and accessibility review · 20 December 2026

The starting tree was clean on `main` at `f41c2b4`. PR #3 had already merged all of Phase 4. The working environment was macOS 27.2 arm64, Apple Clang 21.0.0, CPython 3.11.4, uv 0.11.13, Playwright 1.66.1, Chromium Headless Shell 161.0.8219.4 and Chrome 159.0.8154.108. All example choices and text were synthetic.

## Before and after

| Area | Before | After |
| --- | --- | --- |
| Phone code | [Baseline](p51-before-baseline-390.png) split the candidate declaration between type and pointer. | [Baseline](p51-baseline-390.png) keeps each parameter together. Both practice and assessment text still match their source. |
| Prediction | Unselected option outlines had a 1.65 to 1 contrast against white. Long reasons could require a second scrolling area. | [Practice](p51-prediction-1440.png) has 3.65 to 1 outlines, larger code, four visual steps and an announced step number. Reasons wrap in full. Focus and forced-colour selections have distinct outlines. |
| Speed | The [table](p51-before-debrief-1024.png) called the figure a median ratio. That could be read as the median of the 20 paired ratios. | The [common-scale plot and table](p51-debrief-1024.png) label **0.98118** as the ratio of medians. The median paired ratio is **0.99233**. Noise precludes a speedup claim. [Python-only practice](p51-fallback-1024.png) offers no timing. |
| Interaction | A dry run could leave controls on screen when its script failed. During saving, focus could fall back to the document. | Controls wait for the script. Save status stays visible outside the busy form. A failed save offers keyboard recovery. [Privacy at 200%](p51-zoom-data.png) distinguishes keeping text for downloads from showing it after reload. |
| Feedback | The trace announcement repeated both complete iteration panels. Both result disclosures had the same name. | [Divergence](p51-divergence-1440.png) announces the changed dependency and output, with full details in place. The [summary](p51-results-1024.png) names each disclosure by mission for assistive technology. The [report](p51-report-390.png) underlines the selected example and names the transfer tables explicitly. |

## Manual visual review

Inspected actual Chromium captures made at 1440×900, 1024×768 and 390×844. Reviewed the lab, guide and privacy controls, prediction, trace, first differing write, timing evidence, results, assessment, simulated clock and report. Checked narrow code, indentation, action placement, spacing, labels, selected states, missing data and the distinction between synthetic and practice views. Reviewed the visible English and scientific wording. B can differ for a permitted input even when one reading matches. No B timing is offered.

Inspected Chrome at 200% zoom with a 1440×900 window, giving a 720×450 CSS viewport. The privacy dialogue scrolls internally and the keyboard focus ring remains visible. The report reflows to one column. An initial scrolled headless capture was blank and the full-page zoom capture was cropped. Fresh viewport captures from the top and layout measurements confirmed the visible width. No page-wide horizontal overflow was observed. Smaller code regions can scroll with focus.

## Automated verification

| Check | Observed |
| --- | --- |
| Native builds and reference | Benchmark build succeeded. 28 assessment checks passed, including 512 comparisons. All 49 ASan and UBSan checks passed. |
| Reproduction | Tutor training matched the prior evaluation. Generated local practice fixtures. Analysis matched the saved mixed synthetic report byte for byte. |
| Full suite | **301 passed**, including seven new accessibility and offline cases. The first browser regression run had eight failures. Seven expected the previous descriptions and one exposed a 13 px tablet action overrun with the experimental selector. Updated the exact descriptions to include step, disclosure and prompt. Tightened short-screen spacing and retained the action-fit assertion. All 17 focused layout and selector cases passed on rerun. |
| No prior builds or compiler | **267 passed, 34 skipped** in a temporary copy with compiler tools off PATH. The skips were nine assessment, two benchmark and 23 practice checks requiring native builds. |
| axe-core 4.10.3 | Zero reported violations in 39 initial and 54 final state/viewport combinations. Scanned WCAG 2.0/2.1 A and AA, 2.2 AA and best-practice tags. The initial scan missed visible issues caught by inspection. Only automated violations were counted. |
| Screen-reader semantics | Chromium accessibility snapshots and computed names/descriptions covered code regions, radio groups and endpoints, step and tutor text, trace provenance, judgement prompt, timing table and exclusions. Checked focused progress, atomic trace updates, a forced-colour selection and skip links. |
| Keyboard and recovery | Playwright drove both missions and all eight synthetic tasks at actual 200% Chrome zoom with reduced motion. Opened both report disclosures. Checked 500-character responses, slow and interrupted saves, conflicting submissions, privacy failure, missing scripts and a reply lost after acceptance. Reload resumed task two without resubmitting task one. |
| Offline operation | After setup the browser allowed only its loopback origin. Both missions, replay, mixed and empty reports, assessment and simulated follow-up completed at all three target widths. No external request was attempted. The separate live Chrome run had zero page errors or external requests. |

The 18 final scans at each size covered prediction, guide, privacy, reflection, A trace, A debrief with assembly, B revision, B divergence, results, mixed and empty reports, welcome, baseline, immediate assessment, clock, delayed transfer, familiar retention and completion.

## Reproduce

```sh
uv sync --frozen --python 3.11 --cache-dir .uv-cache
make benchmark
make assessment
make sanitise
.venv/bin/python -m optilearn.train_tutor > build/p51-training.json
cmp build/p51-training.json docs/evidence/p33-evaluation.json
.venv/bin/python -m optilearn.fixtures
.venv/bin/python -m optilearn.analysis > build/p51-report.json
cmp build/p51-report.json docs/evidence/p43-synthetic-mixed.json
.venv/bin/python -m playwright install --only-shell chromium
.venv/bin/python -m pytest -q
npm install --prefix build/p51-audit --no-save --ignore-scripts --no-audit --no-fund axe-core@4.10.3
OPTILEARN_AXE=build/p51-audit/node_modules/axe-core/axe.min.js OPTILEARN_CAPTURE=p51 .venv/bin/python -m pytest -q tests/test_accessibility.py -k local_journey
git diff --check
.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

Inspected [practice](http://127.0.0.1:8003/), [simulation](http://127.0.0.1:8003/simulation) and [report](http://127.0.0.1:8003/report) in a disposable profile. Withdrew the new rehearsal and stopped the server. The browser suite uses temporary databases. For fallback, copied the Git-visible sources to a fresh temporary directory, synced with the local cache, omitted native builds and ran `env PATH="$PWD/.venv/bin" OPTILEARN_CAPTURE=p51 .venv/bin/python -m pytest -q -rs` there. See [reproduction notes](../TESTING.md#design-and-accessibility).

These checks cover rendered output, browser semantics and scripted interaction. No spoken screen-reader session, disabled-user study or independent educator review took place. They do not establish accessibility conformance, educational impact or real retention. Linux and GNU GCC remain unverified.
