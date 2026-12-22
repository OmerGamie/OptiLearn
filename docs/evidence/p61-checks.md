# P6.1 research verification · 22 December 2026

The tree started clean on `main` at `3e43611`. [PR #4](https://github.com/OmerGamie/OptiLearn/pull/4) already contained P5.2. The [hosted Linux results](p52-checks.md#subsequent-hosted-verification) apply to Phase 5. The P6.1 checks below ran locally on macOS 27.2 arm64, Apple Clang 21.0.0, CPython 3.11.4, uv 0.11.13, Playwright 1.66.1 and Chromium Headless Shell 161.0.8219.4. No application behaviour, model weights, item versions or recorded benchmark sample changed in the source tree.

## Source and implementation review

The [research guide](../RESEARCH.md#what-the-literature-supports) gives bibliographic details, findings, scope and the design choice informed by each work. I checked the original publication records and abstracts for [Biggs](https://link.springer.com/article/10.1007/BF00138871), [Gick and Holyoak](https://www.sciencedirect.com/science/article/pii/0010028583900026) and [Chi and colleagues](https://onlinelibrary.wiley.com/doi/abs/10.1207/s15516709cog1803_3), and the first page and method of [Rittle-Johnson and Star](https://doi.org/10.1037/0022-0663.99.3.561). The agreement method cites [Cohen](https://journals.sagepub.com/doi/10.1177/001316446002000104). This targeted check of design precedents is not a systematic review.

| Check | Reconciled result |
| --- | --- |
| [Curriculum](../CURRICULUM.md) against [allocation and phase order](../../optilearn/study.py) | Four pairs and eight versions. The unused transfer form precedes familiar retention on simulated day 21. |
| [Rubric](../RUBRIC.md) against [review](../../optilearn/review.py) and [report](../../optilearn/report.py) | Only a supplied choice is automatically scored. Both originals are required for a final human mark. Disagreement on one criterion preserves agreement on the other. |
| [Data dictionary](../DATA.md#from-a-stored-response-to-the-report) against [study storage](../../optilearn/study_store.py) and [analysis](../../optilearn/analysis.py) | Missing text, unavailable text, incomplete reviews and unresolved differences have separate meanings. Deletion removes rows from the observable denominator. |
| [Selector evaluation](../TUTOR.md#paired-evaluation) against [frozen outputs](p33-evaluation.json) | The evaluation reproduces byte for byte. Four-topic macro F1 on 32 synthetic texts from 16 held-out seeds was 0.700 for the local classifier and 0.422 for rules. The proposed control is fixed reflection. Neither value measures learning. |
| [Timing](../BENCHMARKS.md#check-the-raw-pairs) against [the driver](../../optilearn/benchmark.c) and [independent arithmetic](../../tests/test_benchmark.py) | A only. Call count is calibrated per run. The ratio of medians and median of within-pair ratios can differ. |

## Commands and results

From the repository root with a supported C compiler and loopback available

```sh
uv sync --frozen --python 3.11 --cache-dir .uv-cache
.venv/bin/python -m playwright install --only-shell chromium
sh scripts/check-release.sh cc
.venv/bin/python -m pytest -q tests/test_assessment.py tests/test_assessment_native.py tests/test_local_tutor.py tests/test_study.py tests/test_report.py tests/test_benchmark.py tests/test_events.py
.venv/bin/python -m optilearn.analysis --replay < docs/evidence/p43-synthetic-mixed.json > build/p61-replayed.json
cmp build/p61-replayed.json docs/evidence/p43-synthetic-mixed.json
.venv/bin/python -m optilearn.benchmark A > build/local-a.json
.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

The initial sandboxed Chromium installer stalled. The retry with access to the user browser cache succeeded and the stalled process was stopped. The [release script](../../scripts/check-release.sh) passed lock and export checks, 28 assessment checks, 49 ASan and UBSan checks and the full **305 tests**. The focused command passed **125**. These counts overlap. The replay and the generated report both matched the checked-in fixture byte for byte. No mandatory gate remains open.

### Recovering a synthetic score

I ran the [reader procedure](../RESEARCH.md#recover-one-delayed-score) on the supplied file. Record 3 was targeted with immediate Y. On delayed X, frames had decision point 1, reviews [0, 1] and [1, 1] and resolution [0, 1]. Prices had decision point 1 and two [1, 1] ratings. Thus (2 + 3) / 2 = **2.5**. Across the [eight cases](p43-checks.md#hand-calculation-for-the-mixed-example), 4 qualified. Both arms had 2 of 4 complete. The invented means were 2.25 and 1.75. With the frames resolution removed in memory, the targeted mean fell to 2 on one eligible pair and the original agreement counts stayed fixed. Removing the second review changed disputed to pending. The [test](../../tests/test_report.py) checks all eight outcomes and both changes.

### Reproducing the timing report

I ran the [raw-pair worksheet](../BENCHMARKS.md#check-the-raw-pairs) on the archived sample and the first fresh A report, saved locally as `build/p61-local-a.json` and copied to the worksheet path. Both used 20 alternating pairs and 16,384 readings. All 40 checksums matched in each report. Times below are milliseconds per batch.

| Run in UTC | Calls per batch | Checksum | Original median (IQR) | Candidate median (IQR) | Ratio of medians | Median paired ratio | Flags |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [19 Dec, 19:22:53](p22-captured-a.json) | 4,096 | 135,028,708 | 3.5185 (0.3910) | 3.5860 (0.4220) | 0.98118 | 0.99233 | Noisy |
| 22 Dec, 11:27:50 | 8,192 | 269,246,436 | 7.2105 (0.1185) | 7.1690 (0.20975) | 1.00579 | 1.00189 | None |

A second CLI check at 13:40:08 UTC used 8,192 calls and yielded a ratio of medians of 1.00007. Neither absence of a noise flag nor values close to one demonstrate a speedup or equivalence. I kept the fresh reports local. B exited 2 with empty standard output and a block message. The original recorded demo remains unchanged.

## Live inspection

I ran Uvicorn from a disposable local copy with the checked runner, model and original timing capture. No existing database, review packet or personal export was used. At 1440×900, 1024×768 and 390×844, Chromium loaded `/`, `/simulation` and `/report` with no-store responses, no page-wide overflow, no external page requests and no page errors. I inspected the initial unselected prediction, optional permission on the synthetic welcome screen and the report's 4 of 8 complete count with both denominators.

A keyboard practice pair reached the decision summary and replay. Two fresh browser contexts completed the synthetic sequence, first X then Y and first Y then X. Each displayed two practice questions, no assistance in any of the eight unaided items, denied the report during baseline, blocked follow-up on day 20 and admitted it on simulated day 21. The report JSON matched the mixed fixture before and after these runs. The visible tables matched the download at all three widths.

These checks establish reproducible software behaviour only. The [future study requirements](../RESEARCH.md#before-any-human-research) include independent educator review, a real visit window, consent, institutional review and a prespecified analysis. No learner outcomes, independent human ratings or real retention have been observed.
