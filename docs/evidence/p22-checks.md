# P2.2 verification · 19 December 2026

P2.2 passed on macOS 27.2 (26B123), arm64, Apple Clang 21.0.0 (clang-2100.4.1.1), CPython 3.11.4, uv 0.11.13, Playwright 1.66.1 and Chromium Headless Shell 161.0.8219.4. The starting tree was clean on `codex/phase-2` at `3280d2d4c02555a797586112d5b377fcb926b2af`. P2.1 was committed there, ahead of the previous handoff. The listing and database schema are unchanged. All interaction inputs were synthetic.

## Run record

```sh
git status --short --branch
git rev-parse HEAD
sw_vers
uname -smr
cc --version
uv --version
uv sync --frozen --python 3.11 --cache-dir .uv-cache
.venv/bin/python -V
.venv/bin/python -m playwright --version
.venv/bin/python -m playwright install --only-shell chromium
make native
make sanitise
make benchmark
.venv/bin/python -m optilearn.benchmark A > build/live.json
.venv/bin/python -m optilearn.benchmark B
build/sensor-bench B
.venv/bin/python -m pytest -q tests/test_benchmark.py
.venv/bin/python -m pytest -q
```

- Baseline **88 passed**. Final **102 passed** with both builds, including nine benchmark tests and five additional browser cases. The existing 256 seeded C/Python comparisons, keyboard practice, transient text, retry, slow request, blank and long input, empty arrays, resume and replay checks remain passing.
- Both C builds were warning-clean. **32 passed** under AddressSanitizer and UndefinedBehaviorSanitizer via `make sanitise`. A separate instrumented driver also exited 0 with no diagnostics. Its times were discarded.
- Both B commands intentionally exited 2 with empty stdout. The driver also rejected unexpected arguments. Tests covered a failed correctness check before launch, bad order and checksums, truncated data, stale build provenance, a changed capture and short or zero durations. No test requires a particular speed or low noise.

```sh
cc -std=c11 -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer optilearn/sensor.c optilearn/benchmark.c -o build/bench-sanitised
build/bench-sanitised A > /dev/null
```

## Real measurement and independent arithmetic

The [captured A sample](p22-captured-a.json) preserves the first complete report, including both checksums for all 20 pairs in order. The [assembly](p22-sensor-arm64.s) is the file used to build its object. A subsequent `make benchmark` reproduced it byte for byte and reproduced the timing binary digest. Check a local build with the following commands.

```sh
cmp build/sensor.s docs/evidence/p22-sensor-arm64.s
shasum -a 256 build/sensor-bench
```

The observed executable SHA-256 was `9aaa758bdc1e354855a567898a2bc51279f7eca8c41ae394ce596cf484dcde44`. Compiler or platform changes can change the digest and instructions. [Build steps, limits and annotations](../BENCHMARKS.md) explain the address checks, scalar reload and two vector paths.

The [independent test](../../tests/test_benchmark.py) advances a repeating input by addition, computes the expected checksum and sorts each series using rational arithmetic. It uses the four bracketing order statistics for the two quartiles and averages the middle two entries for the median. It does not call the production statistics functions. It checks each paired ratio distribution separately. Run it directly on the capture and a fresh report after the build.

```sh
.venv/bin/python -m optilearn.benchmark A > build/repeat.json
PYTHONPATH=tests .venv/bin/python - <<'PY'
from test_benchmark import verify_report
import json
for name in ("docs/evidence/p22-captured-a.json", "build/repeat.json"):
    with open(name) as stream:
        report = json.load(stream)
    verify_report(report)
    print(name, report["calls_per_batch"], report["expected_checksum"], report["summary"])
PY
```

| Run | Calls per batch | Sum per variant | Original median / IQR (ns) | Candidate median / IQR (ns) | Ratio of medians | Flag |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Reviewed capture | 4,096 | 135,028,708 | 3,518,500 / 391,000 | 3,586,000 / 422,000 | 0.981177 | Noisy |
| Local repeat | 8,192 | 269,246,436 | 7,091,000 / 273,500 | 7,069,500 / 343,750 | 1.003041 | None |

Both reports passed recomputation. The calibration selected different batch sizes. Each row compares only its own paired variants. The first run remains visible in the demo with the warning. The direction of the small median gap changed on repetition. Neither the measurements nor the assembly justify promising a speedup.

## Browser and fallback

```sh
.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

[The lab](http://127.0.0.1:8003/) returned HTTP 200. With the server running, the following inspected a fresh pair per viewport. Reset leaves a fresh practice row. The server was stopped after inspection.

```sh
OPTILEARN_CAPTURE=p22 PYTHONPATH=tests .venv/bin/python - <<'PY'
from test_mission import sync_playwright, test_benchmark_view
with sync_playwright() as p:
    browser = p.chromium.launch()
    for w, h in [(1440, 900), (1024, 768), (390, 844)]:
        page = browser.new_page(base_url="http://127.0.0.1:8003", reduced_motion="reduce")
        test_benchmark_view(page, w, h)
        page.close()
    browser.close()
PY
```

- [Prediction](p22-prediction-1440.png), [first difference](p22-divergence-1440.png) and [results](p22-results-1024.png). The server withheld the sample before A's debrief, during B and after replay. [One matching reading](p22-blocked-390.png) still showed the block.
- Expanded disclosure at [1440×900](p22-compiler-1440.png), [1024×768](p22-compiler-1024.png) and [390×844](p22-compiler-390.png). Checked wrapping, visible sample size, table, focus and readable instructions. The suite also checked 320×568 and 720×450. The rendered values match the capture and the excerpts match the assembly after normalising spacing and removing comments.
- [200% browser zoom](p22-zoom.png) in installed headless Chrome 159 with a temporary profile. The 1440×900 viewport became 720×450 CSS pixels, document width 720. The ordinary zoomed screenshot was blank. A direct viewport capture showed the expanded disclosure. Keyboard-only completion opened and closed it in Chromium.
- A temporary source copy used `git ls-files -co --exclude-standard`, omitting build outputs, local guidance, the database and environments. With `CACHE` pointing to the original absolute uv cache, these checks ran from the temporary root. A returned 1 with zero bytes on stdout. B returned 2. **77 passed, 25 native tests skipped** without binaries or a compiler on PATH. The [phone fallback](p22-fallback-390.png) retained the labelled Python trace and withheld numbers. After the developer build **102 passed** in the copy.

```sh
uv sync --offline --frozen --python 3.11 --cache-dir "$CACHE"
env PATH="$PWD/.venv/bin" .venv/bin/python -m optilearn.benchmark A
env PATH="$PWD/.venv/bin" .venv/bin/python -m optilearn.benchmark B
env PATH="$PWD/.venv/bin" OPTILEARN_CAPTURE=p22 .venv/bin/python -m pytest -q -rs
make benchmark
.venv/bin/python -m pytest -q
```

The sandbox stalled the first browser installation check and denied Chromium launch and loopback binding. Approved local retries succeeded and the stalled installer was terminated. No mandatory gate remains failing. Linux, GNU GCC, physical phones, screen-reader output and other browser engines remain unverified.
