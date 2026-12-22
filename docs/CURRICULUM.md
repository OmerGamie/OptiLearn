# When can a load move out of a loop?

**Lecturer material. Contains answers.** The [bank](../optilearn/assessment.py) holds eight unaided items. Only the sensor pair is in the [practice lab](MISSIONS.md). Keep this page, the [rubric](RUBRIC.md), tests and solutions away from learners. A local source checkout exposes them to anyone with file access.

## Curriculum map

These are intended performances under the [proposed design](RESEARCH.md#what-the-literature-supports). The practice pair elicits a decision and reason before feedback. Only the unaided items contribute to the assessment scores.

| Objective | Practice evidence | Unaided items | Evidence to look for |
| --- | --- | --- | --- |
| Decide whether caching preserves every result under a specific contract | Predict separately on `sensor-a-v1` and `sensor-b-v1` with identical source | Both points items before practice, one transfer form immediately afterwards, the other at follow-up, then both familiar samples items | Decision point for the correct choice on each task. Inspect both directions of error. |
| Distinguish a stable address from a stable value | Follow the first write through `out` and next read through `factor` on B, compare with A | `points-37-v1` and `points-62-v1`, then `samples-54-v1` and `samples-18-v1` | Dependency point for locating the repeated read and the possible intervening store or excluding it by the contract |
| Reason about time order even when the source is inside the array | Step through B with one reading, then three. Identify when the changed value can be observed. | X pairs `frames-v1` with `prices-v1`. Y pairs `levels-v1` with `bins-v1`. | Dependency point for distinguishing a source written first from one written last, including a descending traversal |
| Prove safety or refute it with one permitted input | Explain A's invariant, inspect B's first difference, write a reusable rule | All eight, particularly the two safe overlapping cases and their unsafe counterparts | Justification point for an all-input argument or a specific differing result consistent with the code |
| Separate correctness from runtime | Predict speed separately, inspect the noisy A sample and explain the B block | No speed item in this bank | Practice discussion only. The 0–3 score cannot support an inference about compiler knowledge. |

## What an item contains

To inspect exactly one learner-facing version locally after setup, run this from the repository root.

```sh
.venv/bin/python - <<'PY'
from optilearn.assessment import ITEMS
item = ITEMS["frames-v1"]
print(item.title, item.inputs, item.storage, item.listing, item.question, item.choices, sep="\n\n")
PY
```

Every item gives a setting, inputs, pointer relationship and the compiled C11 source for the original and proposal. It asks for Safe, Unsafe or Unsure, the repeated read and any store that could affect a later read, then a reason valid for all inputs or a failing input with a difference. The wording and choice sequence are common. There is no hint, selected choice, colour cue, output, worked input or timing. Change the version if the code, contract, wording or key changes. Keep older versions identifiable.

- **Baseline** uses tournament scores and a separate or shared bonus. Use it unaided before practice. Give no correction that would teach the comparison.
- **Retention** returns to sensor calibration with a new trim expression and a fixed increment. The two probes check familiar reasoning at follow-up. They are distinct from both practice and transfer.
- **Transfer X and Y** use unseen settings and four new listings. Both forms contain one forward and one descending traversal, one early and one late source write, the same arithmetic and the same response demand. X uses a final array cell with zero-based `while` loops. Y uses the first cell and one-based `for` counters. The direction associated with safety changes between forms. Rejecting all overlaps fails on both forms.

Membership is unordered. The [synthetic rehearsal](RESEARCH.md) counterbalances X then Y against Y then X at immediate and simulated 21-day follow-up, with both within-form orders across conditions. Do not present catalogue order, disclose the balance or give hints, execution feedback or solutions during unaided assessment. Keep transfer unseen until its assigned occasion. Structural matching alone cannot establish equal difficulty.

## What counts as transfer

The [schedule](../optilearn/study.py) serves baseline, practice, immediate X or Y, the other form on simulated day 21, then familiar retention. For each transfer form the repeated read can alias a destination even in the safe item. A learner who rejects every overlap misses the case where the source is written last. Conversely, traversal direction alone gives the wrong rule on the other form. The [rubric](RUBRIC.md) therefore asks for the relevant store and a reason as well as a choice.

“Unseen” means the assigned version has not been served earlier in that run. The same operation and response prompts recur. A baseline could prime attention to storage, and the immediate test could itself provide practice. This design cannot measure general programming ability, isolate testing effects or establish equal difficulty. Familiar retention comes last to avoid giving a familiar cue immediately before the primary tasks.

## Lecturer key and worked checks

Assume ordinary single-threaded memory. Each variant starts from its own identical initialised storage with its own pointers. Logical length is 0–8, all initial numbers including separate cells are 0–99 and empty arrays have valid backing storage. For zero length the original skips the loop and the proposal returns before loading. A single element leaves no later read. All writes read the operands before updating the destination. A `const` path permits writes through another pointer. There is no `restrict` promise.

The table gives synthetic checks in increasing array index order. Read the traversal separately, especially for frames. A matching example illustrates the argument. Only the invariant establishes safety.

| Version and listing | Decision | Initial values | Original / proposed | Dependency and justification |
| --- | --- | --- | --- | --- |
| [points-37-v1](../optilearn/items/points.c) | Safe | [5,1,7], bonus 3 | [8,4,10] / [8,4,10] | All writes go to points. No write reaches the separate bonus, so every load equals its initial value. |
| [points-62-v1](../optilearn/items/points.c) | Unsafe | [5,1,7] | [10,11,17] / [10,6,12] | Writing points[0] changes `*bonus` from 5 to 10. Index 1 adds 10 versus 5. |
| [samples-18-v1](../optilearn/items/samples.c) | Unsafe | [3,8,1] | [7,16,9] / [7,12,5] | Writing samples[0] changes `*trim` from 3 to 7. Index 1 adds 8 versus 4 including the fixed increment. |
| [samples-54-v1](../optilearn/items/samples.c) | Safe | [3,8,1], trim 4 | [8,13,6] / [8,13,6] | Only samples change. The separate trim cannot be written, so both variants add the initial trim plus one throughout. |
| [prices-v1](../optilearn/items/prices.c) | Safe | [6,2,5] | [11,7,10] / [11,7,10] | The ascending loop writes prices[n − 1] only after reading `*fee` on the final pass. All loads see the initial fee. |
| [frames-v1](../optilearn/items/frames.c) | Unsafe | [6,2,5] | [16,12,10] / [11,7,10] | The descending loop writes frames[2] first. `*delay` changes from 5 to 10. The next write at index 1 is 12 versus 7. |
| [levels-v1](../optilearn/items/levels.c) | Safe | [4,1,9] | [8,5,13] / [8,5,13] | Descending k reaches levels[0] only at k = 1. That store follows the last `*lift` read. Earlier stores cannot affect it. |
| [bins-v1](../optilearn/items/bins.c) | Unsafe | [4,1,9] | [8,9,17] / [8,5,13] | At k = 1, bins[0] changes `*extra` from 4 to 8. At k = 2, bins[1] becomes 9 versus 5. |

For a shared initial value s and fixed increment d (1 for samples, 0 elsewhere), the source cell becomes 2s + d at its only write. Any later original update adds 2s + 2d instead of s + d. The largest possible destination is 99 + 198 + 2 = 299. All these sums fit in uint32_t. This also explains why even a long test with s = d = 0 can miss a dependency.

[Reproduce the checks](TESTING.md#assessment-bank). **Review status** is unreviewed by an independent educator. The synthetic cases and agreement with a compiler check arithmetic and implementation. Item clarity, parallel difficulty, marker agreement and learning outcomes have not been evaluated with people.
