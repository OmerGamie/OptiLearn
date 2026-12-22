# P6.2 · Local release verification · 22 December 2026

Started on clean `main` at `715f430` with the research package committed. Changes concern the [README](../../README.md), [review guide](../REVIEW.md), checks and documentation. The application, learner tasks, timing capture and [research protocol](../RESEARCH.md) are unchanged.

## Repeat the checks

Follow the [archive instructions](../REVIEW.md#verify-the-source-package) in an empty directory. From the extracted root run

```sh
uv sync --frozen --python 3.11 --cache-dir .uv-cache
.venv/bin/python -m playwright install --only-shell chromium
sh scripts/check-release.sh fallback
sh scripts/check-release.sh cc
.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

Use a second terminal at that root for the [paced demonstration](../../tests/walkthrough.py), [score worksheet](../RESEARCH.md#recover-one-delayed-score) and [timing worksheet](../BENCHMARKS.md#check-the-raw-pairs).

```sh
.venv/bin/python tests/walkthrough.py 8003
.venv/bin/python -m optilearn.analysis --replay < docs/evidence/p43-synthetic-mixed.json | cmp - docs/evidence/p43-synthetic-mixed.json
.venv/bin/python -m optilearn.benchmark A > build/local-a.json
.venv/bin/python -m optilearn.benchmark B
```

The last command deliberately exits 2. Keep fresh timing files local. Stop Uvicorn with Ctrl+C. To rehearse the Python-only demo, start the same server in another unbuilt copy after setup and before running the native checks.

## Observed locally

macOS 27.2 arm64, Apple Clang 21.0.0, CPython 3.11.4, uv 0.11.13, Playwright 1.66.1 and Chromium Headless Shell 161.0.8219.4. Setup used a fresh virtual environment and project cache. Playwright can reuse an installed browser.

| Check | Observation |
| --- | --- |
| Clean fallback before building | 273 passed, 34 expected native skips. No compiler on the test PATH or fitted model. |
| Native release script | 28 assessment checks and 49 checks under ASan and UBSan passed. Full suite passed 307 with zero skips. These counts overlap. Locked dependencies, classifier evaluation, fixture generation, report and replay checks passed. |
| [Three-minute script](../../README.md#three-minute-standalone-demo) in isolated copies | 159.2 seconds with Python and 159.6 seconds with C, including scheduled pauses. A showed unavailable timing or captured evidence respectively. B matched on one reading, diverged at index 1 on three and stayed blocked. Reset returned a fresh unanswered A. No learner was timed. |
| [Mixed example](p43-synthetic-mixed.json) | Byte-identical replay. Fictional row 3 has a resolved 2 on frames and 3 on prices, averaging 2.5/3. Four of eight assignments qualify under the two-complete-task rule. |
| Timing arithmetic | Recomputed the [capture](p22-captured-a.json) and a separate fresh A run from raw pairs. The capture gave median batch times 3.5185 and 3.5860 ms, ratio of medians 0.98118 and median paired ratio 0.99233. The noisy observation establishes no speedup. B wrote only a refusal to standard error. |

### Interface inspection

Visited [practice](http://127.0.0.1:8003/), [dry run](http://127.0.0.1:8003/simulation) and [report](http://127.0.0.1:8003/report) with reduced motion at 1440×900, 1024×768 and 390×844. All three routes returned 200 with no-store, without page errors, external requests or horizontal page overflow. Inspected desktop practice, tablet simulation and phone report captures visually. Keyboard practice and reset worked.

Two synthetic sessions covered X then Y and Y then X, unaided tasks, report blocking during assessment and simulated day 20 denial followed by day 21 access. The independent example download stayed identical to the supplied mixed fixture. No personal data was used. The [earlier accessibility review](p51-checks.md) describes the retained screenshots and scope. Spoken screen-reader output remains unverified.

### Distribution and references

The local ZIP contains one `OptiLearn/` root with 191 regular files. Its allowlist uses the 188 tracked paths at `715f430` with current contents plus this record, [the guide](../REVIEW.md) and [the release tests](../../tests/test_release.py). Compare names and bytes against that list before setup. The SHA-256 sidecar stays outside the ZIP. No Git metadata, authoring prompts, handoffs, local data, review packets, caches, builds, credentials or generated working reports belong in the package. The three versioned JSON references cover the captured A run, synthetic selector evaluation and synthetic report replay. Lecturer keys are included for source review.

The automated checks resolve local Markdown links and anchors and decode all 79 PNGs in Chromium. The [README image](p51-prediction-1440.png) is an actual 1440-pixel-wide practice capture. All five DOI links redirected to publication records. Direct automated requests to ScienceDirect, Wiley and SAGE returned 403 and Springer redirected to a cookie check. See the [earlier publication checks](p61-checks.md) and [bibliography](../RESEARCH.md#what-the-literature-supports). Publisher access can vary.

The [hosted Linux matrix](p52-checks.md#subsequent-hosted-verification) applies to Phase 5. No hosted Phase 6 run, independent educator review, real retention measurement or learning gain is claimed. The package is for local review. No public release was made.
