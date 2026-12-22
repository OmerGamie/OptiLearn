# Does caching the factor save time?

The [captured demo](evidence/p22-captured-a.json) gives **no clear winner**. A is valid because writes to the array cannot change the separate factor. That argument establishes correctness independently of the time measurements. B has a counterexample, so comparing its speed would reward changing the answer.

## Reproduce a run

From the project root after [setup](../README.md#run-locally), use Make and a C11 compiler. The default is `cc`. To select one executable, use `make CC=gcc benchmark` or `make CC=clang benchmark`. This choice also controls the correctness runner, assembly, link and compiler metadata. Check `build/benchmark.json` for the actual compiler and target. Close competing workloads if practical. Keep the raw report even when it is noisy.

```sh
make benchmark
.venv/bin/python -m optilearn.benchmark A > build/local-a.json
cat build/local-a.json
.venv/bin/python -m pytest -q tests/test_benchmark.py
.venv/bin/python -m optilearn.benchmark B
```

The last command intentionally exits 2 with a message on stderr and empty stdout. There is no input selector beyond the mission. Missing builds, a failed check, a stale manifest or malformed results make A exit 1 without a report. Rebuild after source or compiler changes. Logs and local runs belong under the ignored `build/` or `reports/` directory.

For the [browser demo](evidence/p22-compiler-390.png), `make native` suffices. Confirm A, keep or revise, then choose **See debrief** and open **Compiler evidence**. The displayed report comes from the dated Apple Clang capture. No timing runs on a browser request. The server requires all three current A examples to match C and show equal outcomes. It checks the captured JSON digest and its C source identifiers. Missing or altered evidence suppresses the sample. With no correctness executable, [Python practice](evidence/p22-fallback-390.png) continues without timings. An existing executable still works if the compiler later leaves PATH. [B remains blocked](evidence/p22-blocked-390.png), including when both loops give [4].

## Build and measurement boundary

- The [Makefile](../Makefile) builds the warning-clean correctness runner first. The CLI checks A's three teaching inputs against Python using that runner. Its prefix replays never enter the benchmark. The [optimised build](../optilearn/build_benchmark.py) emits `build/sensor.s` from the unchanged [listing](../optilearn/sensor.c), assembles that exact file and links its object with the [benchmark driver](../optilearn/benchmark.c). Both variants share one translation unit, compiler, default target and flags. External calls from a separate driver with `-fno-lto` prevent cross-unit removal or folding of repeated calls. No instrumentation or sanitiser flags enter this build.
- The compiler version, default target, C flags and SHA-256 identifiers for the listing, driver, assembly and executable are recorded at build time. The CLI verifies these file identifiers before timing. It adds UTC start time, OS, architecture, clock, reported resolution, input, warm-up and actual batch size. Identifiers describe a particular build. Different toolchains can produce different bytes.
- The benchmark has one fixed size outside the teaching range. Each variant owns 16,384 unsigned 32-bit readings (64 KiB), initialised to `(17*i + 2) % 100` for zero-based index `i`, and a separate factor of 2. Each batch starts afresh. Calls within it repeatedly update the same buffer. Even at the cap, the final value is at most 99 + 2 × 65,536 = 131,171. This probes reuse of a small working set. It says little about cold data, a single tiny call or different sizes.
- Before timing, each optimised loop runs once and every element is checked. Both then warm up for 256 calls each. Calibration doubles from 256 calls until both trial batches last at least 5 ms or 65,536 calls are reached. A single count is fixed for all 20 measured pairs. Original runs first in odd-numbered pairs starting at pair 1, candidate first in even pairs. No calibration time or discarded outlier enters the sample.
- Two `clock_gettime(CLOCK_MONOTONIC)` readings surround only the repeated kernel calls and loop overhead. Each elapsed value is in nanoseconds per batch. Outside this interval, the driver validates each element against the expected initial value plus twice the call count and sums all outputs into a 64-bit checksum. Both checksums reach stdout after all pairs. Python independently checks the sum, order, count and bounds. The process has a 30-second deadline and a 2,048-byte output limit. Failure discards the comparison.

## How to read the numbers

The headline ratio is **median(original time) / median(candidate time)**. Above 1 favours the candidate. The JSON also describes the distribution of individual within-pair ratios. Their median can differ from the headline ratio. For each distribution, sort the 20 entries and linearly interpolate at zero-based ranks 4.75, 9.5 and 14.25. IQR is Q3 minus Q1, the width of the middle half.

Flag a run as noisy when the IQR exceeds 10% of the median for either time series or the paired ratios. Flag short or resolution-limited batches when any duration is below 1 ms or 100 reported clock ticks. A zero duration suppresses both ratio summaries. These thresholds prompt investigation. They confer no statistical confidence and never decide test success. Examine all pairs, reduce background work and repeat independently. Keep different batch sizes separate.

## Check the raw pairs

First run `make benchmark` and `.venv/bin/python -m optilearn.benchmark A > build/local-a.json` as above. From the same directory, the following reads the [pinned capture](evidence/p22-captured-a.json) and your own report independently of the application’s statistics code. To check the historical numbers without C, run the snippet with only the first filename in the tuple.

```sh
.venv/bin/python - <<'PY'
import json
from math import isclose
from pathlib import Path
from statistics import median, quantiles

for path in ("docs/evidence/p22-captured-a.json", "build/local-a.json"):
    run = json.loads(Path(path).read_text())
    rows = run["pairs"]
    assert run["mission"] == "sensor-a-v1" and len(rows) == run["pair_count"] == 20
    assert run["readings"] == 16384 and run["factor"] == 2
    calls = run["calls_per_batch"]
    checksum = sum((17*i + 2) % 100 + 2*calls for i in range(16384))
    assert checksum == run["expected_checksum"]
    for i, row in enumerate(rows):
        assert row["first"] == ("original", "candidate")[i % 2]
        assert row["original_checksum"] == row["candidate_checksum"] == checksum
    print(path, calls, checksum)
    a = [row["original_ns"] for row in rows]
    b = [row["candidate_ns"] for row in rows]
    stats = run["summary"]
    for name, times in (("original_ns", a), ("candidate_ns", b)):
        q1, mid, q3 = quantiles(times, method="inclusive")
        assert (mid, q3 - q1) == (stats[name]["median"], stats[name]["iqr"])
        print(name, "median and IQR in ms", mid / 1e6, (q3 - q1) / 1e6)
    if min(a + b) > 0:
        headline = median(a) / median(b)
        paired = median(x / y for x, y in zip(a, b))
        assert isclose(headline, stats["original_over_candidate"])
        assert isclose(paired, stats["paired_ratios"]["median"])
        print("ratio of medians, median of ratios", round(headline, 5), round(paired, 5))
    else:
        assert stats["original_over_candidate"] is stats["paired_ratios"] is None
    print("reported flags", stats["flags"])
PY
```

For the capture, check the figures below and the [independent test](../tests/test_benchmark.py). A new run may select a different call count. Compare within each run and retain its metadata. The browser continues to show only the reviewed capture. [P6.1 verification](evidence/p61-checks.md) records a second run with a different batch size. This measurement concerns compiled code. Neither runtime nor a prediction about speed contributes to the [delayed score](RESEARCH.md#recover-one-delayed-score).

### Captured observation

[All 20 pairs and provenance](evidence/p22-captured-a.json) were captured at 19:22:53 UTC on 19 December 2026 on macOS 27.2 arm64 with Apple Clang 21.0.0, `-O2`. Each batch made 4,096 calls. The shortest lasted 3,366 reported clock ticks of 1,000 ns each. Every checksum was 135,028,708.

| Milliseconds per batch | Q1 | Median | Q3 | IQR |
| --- | ---: | ---: | ---: | ---: |
| Original | 3.4255 | 3.5185 | 3.8165 | 0.3910 |
| Candidate | 3.4375 | 3.5860 | 3.8595 | 0.4220 |

The [captured plot](evidence/p51-debrief-1024.png) shows each loop’s first to third quartile on a common 3.4–3.9 ms scale. The vertical line marks the median. Read horizontal positions as times on this scale. The table provides medians and IQR widths, with the quartile endpoints in its accessible row labels. The plot appears only for checked A with a verified capture.

The headline ratio was **0.98118**. The median paired ratio was 0.99233 with quartiles 0.95594 and 1.02130. The 0.0675 ms difference between medians was smaller than either IQR. Both time series crossed the noise threshold. This run establishes neither a reliable ranking nor equal performance.

### What the compiler emitted

Inspect the [exact assembly used for the capture](evidence/p22-sensor-arm64.s). The following selected instructions omit intervening lines. Here `x0` points to the output, `x1` points to the factor and `x2` holds the length.

```asm
; original, scalar loop LBB0_6
ldr      w11, [x1]       ; reload the factor on each pass

; original, disjoint ranges and at least 16 readings
ld1r.4s  { v0 }, [x1]    ; load and replicate the factor
LBB0_11:
add.4s   v1, v0, v1      ; reuse v0 across vector iterations

; candidate
ldr      w8, [x1]        ; load after the empty guard
dup.4s   v0, w8          ; replicate across four lanes
LBB1_6:
add.4s   v1, v1, v0      ; reuse v0 here too
```

The original compares the address ranges before taking a vector path. It retains a scalar path that can see changes through an overlapping pointer. The separate benchmark buffers and length meet the large vector loop conditions. Both vector loops include four four-lane adds per 16 elements.

**Possible explanation.** The compiler can already reuse the original factor on this path. Manual caching may therefore leave little work to save. The listing does not identify the cause of any measured gap. Scheduling, frequency, cache state and order can matter. No hardware counters, core pinning or frequency controls were used. Other builds, machines and inputs require their own evidence.

See [independent recomputation and verification](evidence/p22-checks.md).
