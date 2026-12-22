# Review OptiLearn in five minutes

Use this guide to follow one engineering claim from source code to a test, then see what the teaching prototype can measure. For a classroom-style presentation, use the [three-minute demo](../README.md#three-minute-standalone-demo). This bundle includes lecturer answers. Show learners the loopback application only.

## Verify the source package

In a fresh directory containing the ZIP and its companion checksum, run the following on macOS. On Linux use `sha256sum -c OptiLearn-source.zip.sha256` for the first command. The checksum detects a changed file. It does not authenticate the sender.

```sh
shasum -a 256 -c OptiLearn-source.zip.sha256
unzip -tq OptiLearn-source.zip
unzip -q OptiLearn-source.zip
cd OptiLearn
```

The root should contain `README.md`, `Makefile`, `pyproject.toml`, `uv.lock`, `requirements-dev.txt`, `.gitignore`, the CI workflow, `optilearn/`, `scripts/`, `tests/` and `docs/`. The [evidence directory](evidence/) includes screenshots, synthetic examples, a historical timing capture and its assembly. No Git history, authoring kit, environment, fitted model, databases, packets or executables are needed in the ZIP.

**Prepare before starting the timer.** Use the [quick start](../README.md#run-locally) for a browser-only review. To reproduce the full checks instead, use the following sequence in an unbuilt copy. Setup needs network access. See [Linux prerequisites](TESTING.md#release-checks) for Chromium and native tooling.

```sh
uv sync --frozen --python 3.11 --cache-dir .uv-cache
.venv/bin/python -m playwright install --only-shell chromium
sh scripts/check-release.sh fallback
sh scripts/check-release.sh cc
.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

Run fallback first because it checks for the absence of `build/`. The native command builds and tests the two runners, checks an optimised A build, trains the local model and compares synthetic outputs before running pytest. With no C toolchain, omit that command and use the archived evidence below. Training does not switch free practice away from the default rules. Use a fresh browser profile and invented text.

## Five-minute technical walkthrough

### 0:00–1:00 · Which value can change?

Open [practice](http://127.0.0.1:8003/) and [sensor.c](../optilearn/sensor.c). Locate the load inside the original loop and the cached value after the empty-input guard. Ask which object the array store reaches. In A, no array element is the factor. In B, the first store can alter a later load even though the pointer stays fixed. Compare the [first difference](evidence/p51-divergence-1440.png) with the [contract argument](MISSIONS.md).

### 1:00–2:00 · Where does a prediction become final?

Confirm a prediction with a short invented reason. Reload on the review step. The original choices and question survive, while the reason clears from the page. Keep or revise once. Inspect the [transition rules](../optilearn/practice.py) and [transaction](../optilearn/store.py). The first prediction and question ID are committed together. [Replay tests](../tests/test_events.py) exercise deletion, retries and export boundaries. A local SQLite file is unencrypted. Never enter personal information.

### 2:00–3:00 · What did C verify?

On the trace, identify the engine label. The [runner](../optilearn/runner.c) replays prefixes on independent storage and the [Python checker](../optilearn/native.py) compares them with the reference. These are source-level states. For checked A, open **See debrief** and **Compiler evidence**. Compare the [plot](evidence/p51-debrief-1024.png) and [recorded assembly](evidence/p22-sensor-arm64.s). The original can reuse a load on its vector path. The noisy 20-pair ratio of medians, 0.98118, establishes no speedup. B is ineligible even when one reading matches.

### 3:00–4:00 · What is the experimental comparison?

Open [the simulation welcome screen](http://127.0.0.1:8003/simulation) without starting a run. The [allocation code](../optilearn/study.py) balances the two conditions, transfer forms and item order in blocks of eight. Both conditions use the same practice flow. The experimental local selector chooses an eligible question or falls back to neutral. The control receives fixed general reflection. The [offline evaluation](TUTOR.md#paired-evaluation) instead compares synthetic topic selection against rules. Neither comparison supplies evidence of learning. Unaided tasks have no hints or execution feedback.

### 4:00–5:00 · Who contributes to the score?

Open the [mixed report](http://127.0.0.1:8003/report). If you started a dry run, use a separate browser profile. Only four of eight fictional assignments have two fully scored delayed transfer tasks. [Record 3](RESEARCH.md#recover-one-delayed-score) has totals of 2 and 3, giving 2.5 out of 3. The decision is the only automatic mark. Withhold the resolution on the first task and the whole pair drops out. The report uses fixed examples independent of browser sessions. The 21-day clock advances on command and provides no real retention evidence.

## Checks to repeat after the walkthrough

In a second terminal at the project root, compare the JSON replay with the supplied file. A successful comparison prints nothing. The second command runs the paced demonstration against the running server.

```sh
.venv/bin/python -m optilearn.analysis --replay < docs/evidence/p43-synthetic-mixed.json | cmp - docs/evidence/p43-synthetic-mixed.json
.venv/bin/python tests/walkthrough.py 8003
```

After the native build, run `.venv/bin/python -m optilearn.benchmark A > build/local-a.json`. Use the [independent timing worksheet](BENCHMARKS.md#check-the-raw-pairs) to check both reports. Running `.venv/bin/python -m optilearn.benchmark B` should exit 2 and produce only a block message on standard error. Stop the server with Ctrl+C.

[Release verification](evidence/p62-checks.md) · [Limitations](../README.md#limitations) · [Contributions and AI assistance](../README.md#contributions-and-ai-assistance) · [Research requirements](RESEARCH.md#before-any-human-research)
