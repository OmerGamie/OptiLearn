# Sensor calibration · reviewer notes

The two missions use the same [C11 source](../optilearn/sensor.c) and starting
values. Predict correctness and runtime, rate confidence and give a reason.
Keep the prediction or revise once before exploring the Python trace.
The [catalogue](../optilearn/missions.py) offers three readings, one reading
and no readings for each mission. The starting diagram always describes the
main input. The trace labels the chosen input separately. Results summarise
the main input even when the last selected example was shorter.

These results describe source-level behaviour in ordinary, single-threaded
memory. Native checks cover these bounded inputs. The separate [benchmark](BENCHMARKS.md)
uses larger inputs only for A. The trace never supplies timing data.

## What changes when the factor shares storage?

Start with `out = [2, 3, 4]` and `*factor = 2`. The original reads `*factor`
on each pass. The candidate copies it once before the loop when `n > 0`.

| Contract | Original addends | Original output | Candidate output | First different index |
| --- | --- | --- | --- | --- |
| A · `sensor-a-v1` | 2, 2, 2 | [4, 5, 6] | [4, 5, 6] | None |
| B · `sensor-b-v1` | 2, 4, 4 | [4, 7, 8] | [4, 5, 6] | 1 |

**A.** The factor occupies a separate, stable cell. Every write targets
`out[i]`, so no write can change the factor. Both loops add the same value
to each reading for every permitted input.

**B.** The factor points to `out[0]` in each run's own buffer. The first
write changes that cell from 2 to 4. The address stays fixed, and the
original next reads 4 while the candidate still uses 2. A `const` access
path allows reads through `factor` and leaves writes through `out` possible.
With just `[2]`, both loops give `[4]` because there is no later read.
That agreement cannot establish safety. The three-reading case refutes it.

## Reproduce the Python simulation

From the project root after [setup](../README.md), run

```sh
.venv/bin/python -m pytest -q tests/test_reference.py
.venv/bin/python - <<'PY'
from optilearn.reference import Storage, compare

for result in (
    compare([2, 3, 4], storage=Storage.SEPARATE, factor=2),
    compare([2, 3, 4], storage=Storage.SHARED),
):
    print(result.original.output, result.candidate.output, result.first_divergence)
    for step in result.original.steps:
        print(step.index, step.out_read, step.source, step.addend, step.out_write)
PY
```

[`compare`](../optilearn/reference.py) accepts a list or tuple of 0–8 integer
readings. Each initial value and any separate factor must be in 0–99.
An optional integer `n` must match the length. B derives its factor from
the buffer, so omit the separate factor. Invalid inputs raise `ValueError`.
The largest possible sum is 99 + 198 = 297, well within `uint32_t`.

Each run allocates fresh storage and sets up its factor relationship after
copying. Empty inputs have a backing cell, no loads, no writes and empty
outputs. `Run.cached` records the candidate's initial load or `None` if absent.
Each immutable step gives the zero-based index, array snapshots before and
after the write, the two operands and the value written. Each index is
written once, so the first unequal final index is also the first divergent
iteration. Matching outputs yield `first_divergence = None`.

## Native correctness checks

Run `make native` and then any of these commands. Each invocation takes one case as separate arguments and exits.

```sh
build/sensor-check A 3 2 2 3 4
build/sensor-check B 3 2 3 4
build/sensor-check A 0 2
build/sensor-check B 0
```

- A takes `A n factor` followed by exactly `n` readings. B takes `B n` and exactly `n` readings. B has no separate factor argument.
- Numbers are unpadded unsigned ASCII decimal integers. Length is 0–8 and inputs are 0–99. The driver rejects invalid arguments with exit 2, a diagnostic on stderr and empty stdout.
- A valid reply uses single spaces and LF-terminated ASCII lines. Each variant begins with its name (`original`, then `candidate`) and cached value, or `-` for no cache. Each of its `n` rows gives the index, source (`*factor` or `cached`), addend, `n` values before and `n` after. The indexed entries are the output read and write. An `output` line gives the final array. The reply ends with `first` and the first different index or `-`. For example, B’s second original row is `1 *factor 4 4 3 4 4 7 4`.
- [Python](../optilearn/native.py) accepts a reply only if it matches the entire reference transcript byte for byte. The driver and Python each compute the first difference independently.

The driver calls the actual listing for prefix lengths zero through `n`. Each variant has its own eight-cell array and separate cell, both initialised even at length zero. Every replay copies the initial state and then takes a pointer into that copy. The final replay executes the full input. The previous prefix gives the next step’s before state. The driver reconstructs the addend from that state or the initial cache and retains the untouched suffix in each snapshot.

This works for these loops because length controls only the iteration count and empty guard. The observations establish source-level states for the cases run. They do not count machine loads, prove equivalence by testing or support performance claims.
