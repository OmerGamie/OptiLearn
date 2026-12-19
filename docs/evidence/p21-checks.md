# P2.1 verification · 19 December 2026

The C11 correctness build matched the independent Python simulation on both missions, the boundary cases and 256 seeded comparisons. No performance measurement was attempted. All practice inputs and responses used here were synthetic.

## Environment and setup

The initial tree was clean on `main` at `c05f5b911b20dbea3e85af153a23d5175acf7844`. The earlier handoff predated Git metadata. The [P1.3 evidence](p13-checks.md) and all 52 baseline tests were checked before changes. The [listing](../../optilearn/sensor.c) is unchanged.

```sh
git status --short --branch
git rev-parse HEAD
sw_vers
uname -a
uv --version
.venv/bin/python -V
.venv/bin/python -m playwright --version
cc --version
gcc --version
make --version
uv sync --frozen --python 3.11 --cache-dir .uv-cache
uv lock --check --offline --cache-dir .uv-cache
uv pip check --cache-dir .uv-cache
.venv/bin/python -m playwright install --only-shell chromium
```

macOS 27.2 (26B123), arm64, CPython 3.11.4, uv 0.11.13, GNU Make 3.81, Playwright 1.66.1 and Chromium Headless Shell 161.0.8219.4. The lock was current and all 23 installed packages compatible. Both `cc` and `gcc` identified as Apple Clang 21.0.0 (clang-2100.4.1.1), target `arm64-apple-darwin27.2.0`. No independent GCC or Linux run.

## Build and execution

```sh
make native
build/sensor-check A 3 2 2 3 4
build/sensor-check B 3 2 3 4
build/sensor-check A 0 2
build/sensor-check B 0
.venv/bin/python -m pytest -q tests/test_native.py
make sanitise
.venv/bin/python -m pytest -q
shasum -a 256 optilearn/runner.c optilearn/sensor.c build/sensor-check build/sensor-sanitised
```

The [Makefile](../../Makefile) ran these compiler commands without warnings. The second target also ran `OPTILEARN_SANITISE=1 .venv/bin/python -m pytest -q tests/test_native.py`.

```sh
cc -std=c11 -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror -O0 -g optilearn/sensor.c optilearn/runner.c -o build/sensor-check
cc -std=c11 -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer optilearn/sensor.c optilearn/runner.c -o build/sensor-sanitised
```

| Case | Original | Candidate | First difference |
| --- | --- | --- | --- |
| A, [2, 3, 4], factor 2 | [4, 5, 6] | [4, 5, 6] | None |
| B, [2, 3, 4] | [4, 7, 8] | [4, 5, 6] | Index 1 |
| A and B, [2], initial factor 2 | [4] | [4] | None |
| A and B, empty | [] | [] | None |
| B, eight 99s | 198 followed by seven 297s | Eight 198s | Index 1 |

At B index 1, C reported `1 *factor 4 4 3 4 4 7 4` and `1 cached 2 4 3 4 4 5 4`. Both before states were [4, 3, 4]. With zero readings both variants returned empty output, no steps and no cached value. The [method](../MISSIONS.md#native-correctness-checks) uses fresh prefix replays. Operand labels and addends are reconstructed at source level. Array states come from running the listed C functions.

- **88 passed** in the final suite. This covers 24 reference, 32 runner, two SQLite and 30 browser or HTTP cases. The [native file](../../tests/test_native.py) also passed all 32 cases under AddressSanitizer and UndefinedBehaviorSanitizer with no reported findings.
- The seed `20261219` generates 128 arrays with length cycling from zero through eight. Both contracts run on each array. Both builds matched every expected byte including cache, source, operand, index, complete before and after states, outputs and first difference. Additional fixtures cover zero factors, extrema, empty and one-reading cases. These tests supplement the [contract argument](../MISSIONS.md).
- Nineteen malformed command lines returned exit 2 with empty stdout. Python validation rejected invalid inputs before launch. Controlled test processes exercised invalid bytes, garbage, excessive stdout, stderr, non-zero exit and timeout with open or closed pipes. The tests shorten the deadline to 0.2 s for the sleeping children. The production limits are two seconds and 2,048 output bytes. A missing file and modified trace fields with unchanged final arrays also triggered errors.
- The browser withheld checks before keep or revision. A simulated failure on just the last selectable example changed the whole view to Python only. Raw error text stayed out of the page. Keyboard completion, retry, resume, replay, privacy and responsive layout checks remained passing.

Final local SHA-256 observations follow. Debug build identifiers can change across rebuilds.

```text
0e4ec5dbc1cb4d991ae48a0ba8a98707ca797fdfd74b25f76c7a9373fc9e100c  optilearn/runner.c
28485321747fb812d3e2bdc6879f634a330fe4ca90c282352d9d8665db9b63a4  optilearn/sensor.c
00c614a23cc1a978848d987a09abc8c18ab4c303310a5d5b2e8978bf1c396837  build/sensor-check
495699b05901f6792141ab68734ddfca485dd93c8b3901c2257b9dcdc3687123  build/sensor-sanitised
```

Apple Clang rejected each of the following with an unsupported option for this target. MemorySanitizer and standalone LeakSanitizer are unverified.

```sh
cc -std=c11 -fsanitize=memory optilearn/sensor.c optilearn/runner.c -o build/sensor-msan
cc -std=c11 -fsanitize=leak optilearn/sensor.c optilearn/runner.c -o build/sensor-lsan
```

## Loopback inspection

```sh
.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

[The lab](http://127.0.0.1:8003/) returned HTTP 200. In another terminal, the command below completed both missions, checked the shared write and first difference, submitted a rule, reloaded the results and reset. I repeated it after `mv build/sensor-check build/sensor-check.off` and restored the build with `mv build/sensor-check.off build/sensor-check`. Both runs used the same server. Each reset leaves a fresh local practice row. The server was stopped after inspection.

```sh
OPTILEARN_CAPTURE=p21 PYTHONPATH=tests .venv/bin/python - <<'PY'
from test_mission import sync_playwright, test_pair_views, expect
with sync_playwright() as p:
    browser = p.chromium.launch()
    print("Chromium", browser.version)
    for w,h in [(1440,900), (1024,768), (390,844)]:
        page = browser.new_page(base_url="http://127.0.0.1:8003", reduced_motion="reduce")
        assert page.goto("/").status == 200
        test_pair_views(page,w,h)
        page.locator("[value=reset]").click()
        expect(page.locator("#choice")).to_be_visible()
        page.close()
    browser.close()
PY
```

| Mode | 1440×900 | 1024×768 | 390×844 |
| --- | --- | --- | --- |
| Native | [First difference](p21-native-divergence-1440.png) | [Results](p21-native-results-1024.png) | [First difference](p21-native-divergence-390.png) |
| Python only | [First difference](p21-fallback-divergence-1440.png) | [Results](p21-fallback-results-1024.png) | [First difference](p21-fallback-divergence-390.png) |

Inspected all six full-page captures. The check status appears under the trace heading and in the results. The phone view wraps the status and stacks the two runs without clipping. The same trace remains available when the runner is absent. Both modes state that timings are unavailable.

The sandbox stalled the first installer, denied Chromium launch and blocked the server bind. Approved local retries succeeded. The stalled installer was stopped. Physical devices, screen-reader output and other browsers remain unverified.

## Source-only reproduction

A temporary directory received just the 67 files listed by `git ls-files -co --exclude-standard` at the time of testing, before adding this evidence note. It excluded local guidance, handoffs, build outputs, data and environments. Using the original project's absolute `.uv-cache` path as `CACHE` and the installed Chromium, the following ran from the temporary root.

```sh
uv sync --offline --frozen --python 3.11 --cache-dir "$CACHE"
env PATH="$PWD/.venv/bin" .venv/bin/python -m pytest -q -rs
make native
.venv/bin/python -m pytest -q
```

Without a build or compiler on PATH, 65 passed and 23 C-dependent cases explicitly skipped. After building, all 88 passed. A prior run in the working folder also exercised both modes before the last browser regression case was added (64 passed and 23 skipped without C, 87 passed with C). No mandatory check remains failing.
