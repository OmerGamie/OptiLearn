# Reproducing the practice and assessment checks

Start at the project root with the [locked setup](../README.md#run-locally). Use Python 3.11+ and a local environment where Chromium can launch and Uvicorn can bind to 127.0.0.1. No running development server is needed for pytest.

```sh
uv lock --check --offline --cache-dir .uv-cache
uv pip check --cache-dir .uv-cache
.venv/bin/python -m playwright install --only-shell chromium
make benchmark
make assessment
.venv/bin/python -m pytest -q
```

| Check | Command | Scope |
| --- | --- | --- |
| Python reference alone | `.venv/bin/python -m pytest -q tests/test_reference.py` | Both contracts, exact steps, edge cases and invalid inputs |
| Native semantics | `.venv/bin/python -m pytest -q tests/test_native.py` | After `make native`, checks both contracts, complete transcripts, seed 20261219, malformed arguments and process failures |
| Benchmark | `.venv/bin/python -m pytest -q tests/test_benchmark.py` | Independent recomputation on the [capture](evidence/p22-captured-a.json) and a fresh CLI run, blocked B, bad replies, missing checks and noise flags |
| Benchmark screens | `OPTILEARN_CAPTURE=p22 .venv/bin/python -m pytest -q tests/test_mission.py -k test_benchmark_view` | Refresh selected P2.2 screenshots on a temporary server. Use an unbuilt copy for fallback |
| Instrumented correctness | `make sanitise` | Builds both correctness runners under AddressSanitizer and UndefinedBehaviorSanitizer, then tests both. Requires compiler and runtime support |
| Store | `.venv/bin/python -m pytest -q tests/test_store.py` | Competing submissions, a saved P1.2 row, reopening B and atomic replay |
| Web and UI | `.venv/bin/python -m pytest -q -m browser` | Real Uvicorn on a free loopback port and real Chromium with reduced motion |
| Compiler absent from PATH | `env PATH="$PWD/.venv/bin" .venv/bin/python -m pytest -q` | Run in an unbuilt checkout with Chromium installed. The 34 C-dependent checks skip. An existing binary still works without a compiler. |
| Capture current traces | `OPTILEARN_CAPTURE=p21 .venv/bin/python -m pytest -q -s tests/test_mission.py -k test_pair_views` | Saves three PNGs for the observed mode. Repeat with and without the build |
| Refresh historical views | `OPTILEARN_CAPTURE=1 .venv/bin/python -m pytest -q` | Writes twelve files using P1.3 names. Use the historical source in a separate copy to preserve the record |

For no skips, run `make benchmark` for both practice builds and `make assessment` for the item harness. With only `make native`, two optimised driver tests and nine assessment checks skip. For compiler-free practice omit the builds. Native verification is then pending locally. The [input contract](MISSIONS.md#native-correctness-checks) gives direct runner commands. To inspect both states, start without a build, keep a prediction and look for **Python simulation only**. Run `make native` in another terminal and reload the trace. Check for **Native C matched the Python simulation at every step**. After A, choose **See debrief** and open **Compiler evidence** by keyboard. Check the captured sample against [the report](BENCHMARKS.md). In B select one reading and verify timing remains blocked. Repeat through the summary. The app never builds at request time.

The [browser checks](../tests/test_mission.py) examine response bodies including non-visible content, check the resource list, reject known answer strings and arrays, verify the unselected initial state and check that reviewer notes are outside the served tree. They compare both functions with the checked-in C file and, when present locally, the original specification. These checks supplement design review. String checks alone cannot detect every possible disclosure.

## Practice questions

Run the focused checks and generate the [developer view](TUTOR.md#developer-view) after setup.

```sh
.venv/bin/python -m pytest -q tests/test_tutor.py tests/test_mission.py -k tutor
mkdir -p build
.venv/bin/python -m optilearn.tutor_demo > build/tutor.html
```

To refresh the seven [P3.2 captures](evidence/p32-checks.md), prefix the focused pytest command with `OPTILEARN_CAPTURE=p32` after the native builds. Check an initial prediction without a prompt, one question after commitment, the same wording after reload, and no second question on revision. Restart with `OPTILEARN_TUTOR=general` and use a fresh session to compare the fixed question. Both modes use one self-paced keep or revision. Check the synthetic page directly from disk.

## Local classifier

After setup, train twice and compare the model bytes and held-out report. The model is optional for the default lab. The tests train independent fixtures and also exercise missing and damaged builds.

```sh
.venv/bin/python -m optilearn.train_tutor
cp build/tutor-v1.json build/p33-first-model.json
PYTHONHASHSEED=33 .venv/bin/python -m optilearn.train_tutor > build/p33-repeat.json
cmp build/tutor-v1.json build/p33-first-model.json
cmp build/p33-repeat.json docs/evidence/p33-evaluation.json
.venv/bin/python -m pytest -q tests/test_local_tutor.py tests/test_mission.py -k local_tutor
```

For the eight [P3.3 captures](evidence/p33-checks.md), prefix the focused pytest command with `OPTILEARN_CAPTURE=p33` after the native builds. Check the [model startup command](TUTOR.md#experimental-local-ai), labelled review, uncertain and unavailable states, and unchanged keep or revision. The captured evaluation includes synthetic IDs only. The [tests](../tests/test_local_tutor.py) reconstruct both confusion matrices, macro F1 and coverage from the actual questions. Revisit the version and digest before changing the corpus, split, training or model.

## Assessment bank

After setup, run `make assessment` whenever a listing or contract changes. It compiles the [fixed harness](../tests/assessment_runner.c) and runs the [bank and scoring tests](../tests/test_assessment.py) and [reference and native tests](../tests/test_assessment_native.py). To recheck an existing build and inspect individual lecturer examples, run

```sh
.venv/bin/python -m pytest -q tests/test_assessment.py tests/test_assessment_native.py
build/assessment-check points-37-v1 3 5 1 7
build/assessment-check frames-v1 6 2 5
.venv/bin/python -m pytest -q tests/test_mission.py -k 'initial_payload or assessment_material or pair_order'
```

After the ID supply a scalar only for a separate cell, then 0–8 values. Numbers are unsigned unpadded decimal integers in 0–99. Invalid calls exit 2. The first line is the original final array and the second the proposal in array order. Two empty lines represent empty outputs. The [curriculum](CURRICULUM.md) explains why outputs agree or differ. The [P3.1 record](evidence/p31-checks.md) includes browser checks and limits. To refresh the four captures on a temporary loopback server after all builds, run `OPTILEARN_CAPTURE=p31 .venv/bin/python -m pytest -q tests/test_mission.py -k test_benchmark_view`.

## Rehearse the standalone demonstration

Start [the server](../README.md#run-locally) on 8003. In another terminal at the project root, run the following command. Substitute the actual port if needed.

```sh
.venv/bin/python tests/walkthrough.py 8003
```

The separate [script](../tests/walkthrough.py) opens a fresh Chromium context, pauses for reading, types synthetic explanations with a delay and prints elapsed seconds for each checkpoint. It checks the identical listings, A’s compiler evidence or unavailable timing, B’s accidental match and first difference, and a reset to a new unanswered A. It exercises the normal practice database and resets its own pair. A fresh row remains. This checks a proposed presentation schedule, without timing any people or C code. Use the [walkthrough](../README.md#three-minute-standalone-demo) for a live demo.

## Inspect the actual screen

Run the [startup command](../README.md#run-locally). At 1440×900 and 1024×768, inspect both loops, the starting memory, decision and action. At 390×844 scroll through the page in reading order. Check that only code can scroll sideways. Repeat at 200% browser zoom from a 1440×900 viewport. Tab to Pointer guide, press Enter and Escape, then inspect C11 headers, both code blocks and Text view. Use the keyboard to commit a choice, speed expectation, confidence and reason. Revise once and compare both answers at the trace, then open the debrief. Start Mission B. Check that the same listing appears with one shared cell and no selected answer. Keep the prediction. Use Tab to enter the example and index groups and arrow keys to switch. Compare one reading, no readings, then index 0 and index 1 of the three-reading input. Check the status announcement, both decisions, rule validation, completion and replay. Repeat with incorrect predictions and check the written feedback.

Check that a blank or whitespace-only reason blocks submission. Reload after committing to confirm that the choices remain and the reason disappears. Use Back after navigating away and check that a stale tab cannot replace the saved answer. The suite also holds a POST, drops its response after the server commits and retries. It uses temporary databases and synthetic inputs only.

See the [P2.2 benchmark checks](evidence/p22-checks.md), [P2.1 native and fallback checks](evidence/p21-checks.md), [P1.3 run](evidence/p13-checks.md), [P1.2 run](evidence/p12-checks.md) and [Python trace](MISSIONS.md#reproduce-the-python-simulation). The [P1.1 run](evidence/p11-checks.md) records the earlier preview.

## Release checks

For a source ZIP, [verify the checksum and extract it](REVIEW.md#verify-the-source-package) first. [Release tests](../tests/test_release.py) check relative document links, local heading targets and Chromium decoding of every evidence PNG. Run `.venv/bin/python -m pytest -q tests/test_release.py` after browser setup to repeat just these checks. External references need a separate check. See [local results](evidence/p62-checks.md).

Use a fresh extraction or checkout and uv 0.11.13 to match the [workflow](../.github/workflows/ci.yml). On Linux install Make and the selected C11 compiler with ASan and UBSan runtimes. For a new Ubuntu host add `--with-deps` to the Playwright installation command. Setup needs network access. Run the following from the repository root.

```sh
uv sync --frozen --python 3.11 --cache-dir .uv-cache
.venv/bin/python -m playwright install --only-shell chromium
sh scripts/check-release.sh fallback
sh scripts/check-release.sh cc
```

Run fallback first. It refuses a pre-existing `build/` directory and gives pytest only the virtual environment on PATH. This exercises practice without C or fitted weights, including the unavailable experimental selector. For a clean compiler comparison repeat setup in separate directories and replace `cc` with `gcc` and `clang` respectively. Check the identities printed by the tools. On macOS an executable named `gcc` can be Apple Clang.

The [script](../scripts/check-release.sh) checks the lock, installed dependencies and exact hashed pip export with uv offline. Each native run builds both drivers and the item harness, runs the sanitiser suite, verifies compiler identity, trains the selector, generates synthetic fixtures, compares the evaluation and report with recorded evidence, checks report replay and runs the full suite. Expect zero skips with native builds. The CLI measures A during testing. Timing values are machine dependent and never used as a performance threshold.

The workflow starts separate Ubuntu jobs on pull requests, pushes to main or manual dispatch. It grants read access to contents, leaves no checkout credential and uploads no artefacts. Local runs and workflow linting are recorded in the [release matrix](evidence/p52-checks.md). To verify offline operation independently, disconnect external networking after setup while keeping loopback available. `UV_OFFLINE` alone limits only uv.

## Updating dependencies

After changing `pyproject.toml`, run `uv sync --cache-dir .uv-cache --python 3.11` and regenerate the pip export with the command below. Reinstall Chromium if Playwright changes. Recheck the locked environment and the pip fallback separately.

```sh
uv export --cache-dir .uv-cache --frozen --no-header --no-emit-project --no-annotate --output-file requirements-dev.txt
```

## Event history and exports

Run the following after the locked setup. For the full browser path with native references, build the native targets first.

```sh
.venv/bin/python -m optilearn.fixtures
.venv/bin/python -m pytest -q tests/test_events.py
OPTILEARN_CAPTURE=p41 .venv/bin/python -m pytest -q tests/test_events.py tests/test_mission.py -k 'test_events or data_controls or private_exports'
```

[Replay the synthetic JSON](DATA.md#reproduce-a-synthetic-pair). Run the generator twice to compare the JSON and CSV bytes. The [event tests](../tests/test_events.py) cover migration, competing requests, rollback, stale permission, erasure, session separation, schema failures, evidence references and hostile spreadsheet cell prefixes. The browser checks exercise real downloads, keyboard control, cancellation, confirmation and reload in temporary sessions. The capture variable refreshes the tablet and phone privacy views.

In the [live lab](../README.md#run-locally), open **Privacy and exports**. Start with saving off. Commit a synthetic reason, turn saving on and revise. Only the revision should have text in the JSON. Withdraw permission and download again. Both reasons should be null and both choices should remain. Delete the session and verify the empty prediction. See the [P4.1 record](evidence/p41-checks.md) for the measured results and limitations.

## Synthetic protocol

Run the [study state and reviewer tests](../tests/test_study.py) and [Chromium rehearsal](../tests/test_simulation.py) with the locked setup. Browser checks use temporary SQLite files and an independently trained synthetic model.

```sh
.venv/bin/python -m pytest -q tests/test_study.py tests/test_simulation.py
OPTILEARN_CAPTURE=p42 .venv/bin/python -m pytest -q tests/test_simulation.py
```

For a live run follow [the protocol](RESEARCH.md). Confirm a saved browser resumes the same step after restarting the server. On day 20 check that the follow-up has no entry action. On day 21, try the missed branch in a separate run. Check that only explicitly permitted explanations from closed runs enter the two packets. Unavailable marks stay unset. In **Dry run data**, revoke text retention and repeat the export. Delete the rehearsal to return to a fresh start.

The [evidence record](evidence/p42-checks.md) includes run commands, observed order, keyboard zoom, blocked requests and review checks. The capture command refreshes six synthetic views in a fresh temporary database. No external evaluation service is required.

## Research package

Use the [score reconstruction](RESEARCH.md#recover-one-delayed-score) and [timing worksheet](BENCHMARKS.md#check-the-raw-pairs) from the repository root. The former needs only the mixed example and locked Python environment. The latter can check the archived sample alone, or also check a local C run after `make benchmark`. No saved session or reviewer packet is required.

```sh
.venv/bin/python -m pytest -q tests/test_report.py tests/test_benchmark.py
.venv/bin/python -m optilearn.analysis --replay < docs/evidence/p43-synthetic-mixed.json | cmp - docs/evidence/p43-synthetic-mixed.json
```

The report test reconstructs the released cases, removes the worked resolution in memory and then removes one reviewer. Check the distinction between disputed and pending. The timing test pins both historical ratios while the live test accepts fresh timings and checks the statistics independently. See [P6.1 checks](evidence/p61-checks.md).

## Synthetic lecturer report

After setup, exercise the [arithmetic and snapshot tests](../tests/test_report.py) and the [real browser downloads](../tests/test_report_browser.py).

```sh
.venv/bin/python -m pytest -q tests/test_report.py tests/test_report_browser.py
.venv/bin/python -m optilearn.analysis --example mixed | cmp - docs/evidence/p43-synthetic-mixed.json
.venv/bin/python -m optilearn.analysis --replay < docs/evidence/p43-synthetic-mixed.json | cmp - docs/evidence/p43-synthetic-mixed.json
```

The first comparison regenerates the fictional rows. The second validates and recomputes from them, ignoring the saved summary. Try `--example empty`, `--example partial` and `--example complete` for edge cases. See the [worksheet and screenshots](evidence/p43-checks.md).

Open [the report](http://127.0.0.1:8003/report) on a running server outside an active rehearsal. Tab through the cohort links, download and disclosures. Check both tables inside the form breakdown, empty means and keyboard focus. Download each JSON and compare its summary against the tables. An active simulation should return HTTP 403 on both report routes.

For a separate offline aggregate of an existing, synthetic-only rehearsal file use `.venv/bin/python -m optilearn.analysis --study data/synthetic-study.sqlite3`. Keep the output private. This optional command requires the version 1 study schema. Tests use disposable databases. The browser has no access to local aggregate results.

## Design and accessibility

Run the [journey and recovery tests](../tests/test_accessibility.py) with Playwright installed. They use a temporary database and a real loopback server. The three journeys intercept requests and reject destinations outside the local origin. Exercise both missions, the report, empty data, all eight unaided items and the simulated clock. Other tests examine the accessibility tree, forced colours, a missing module, denied saves, a lost reply, long input and the numerical alternative to the timing plot.

```sh
.venv/bin/python -m pytest -q tests/test_accessibility.py
```

For the additional automated scan, install the checker once under ignored build storage. The app and normal suite need no npm installation. The browser loads the local script before each navigation. This command also saves full-page captures under `build/p51-after/`.

```sh
npm install --prefix build/p51-audit --no-save --ignore-scripts --no-audit --no-fund axe-core@4.10.3
OPTILEARN_AXE=build/p51-audit/node_modules/axe-core/axe.min.js OPTILEARN_CAPTURE=p51 .venv/bin/python -m pytest -q tests/test_accessibility.py -k local_journey
```

For manual inspection start the [local lab](../README.md#run-locally). Check 1440×900, 1024×768 and 390×844, then use a real 200% browser zoom at 1440×900. Enable reduced motion. Tab through the pointer guide, memory view, prediction and revision. Use arrow keys for radio groups, Enter for actions and Escape for dialogues. Inspect the checked A quartiles, first different B write and final rule. Check the same pages without native builds. In a disposable synthetic session visit the report before starting the dry run, expand both sections, and repeat with the empty example. Rehearse both visits by keyboard. Check that saving, recovery and the active step are understandable without colour.

See [observations and limits](evidence/p51-checks.md). Browser accessibility snapshots describe semantics. They cannot verify how a particular screen reader speaks or how a learner experiences the activity.
