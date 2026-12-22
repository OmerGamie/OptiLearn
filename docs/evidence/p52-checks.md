# P5.2 release checks · 20–22 December 2026

Started on clean `main` at `8c84379` with P5.1 committed. All inputs for the checks were synthetic. During the original local checks nothing was pushed. The [workflow](../../.github/workflows/ci.yml) passed local lint. The later PR run is recorded below.

## Observed locally

| Platform | Configuration | Assessment | ASan and UBSan | Full pytest |
| --- | --- | --- | --- | --- |
| macOS 27.2 arm64, CPython 3.11.4 | Apple Clang 21.0.0, workspace and clean copy | 28 passed | 49 passed | 303 passed |
| Ubuntu 24.04 arm64 container, CPython 3.11.15 | GNU GCC 13.3.0 | 28 passed | 49 passed | 303 passed |
| Same Ubuntu image | Clang 18.1.3 | 28 passed | 49 passed | 303 passed |
| macOS and Ubuntu, unbuilt copies | No compiler on PATH, no fitted model or C executable at startup | Python checks only | Inapplicable | Each passed 269 and skipped 34 native cases |

Counts overlap. The full suite includes 76 browser-marked cases. It exercises the reference model, native transcript comparisons, real timing CLI, HTTP and Chromium, SQLite migrations, competing submissions and replay, tutor failure paths, isolated assessments, study allocation, simulated follow-up, two-reviewer scoring and report replay. The native skips cover 23 practice, two benchmark and nine assessment cases. The sanitiser target instruments the two correctness runners. The optimiser and timing results are checked separately.

## Reproduction

I copied Git-visible files, including the P5.2 changes, into a fresh temporary directory. No development handoffs, local stores, virtual environment, builds or packets were copied. The following works from the project root on the tested Mac with uv 0.11.13 and Make.

```sh
work=$(mktemp -d)
git ls-files -co --exclude-standard -z | COPYFILE_DISABLE=1 tar --no-xattrs -cf - --null -T - | tar -xf - -C "$work"
cd "$work"
uv sync --frozen --python 3.11 --cache-dir .uv-cache
.venv/bin/python -m playwright install --only-shell chromium
sh scripts/check-release.sh fallback
sh scripts/check-release.sh cc
.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

The fresh project cache required package downloads. Playwright could reuse its browser cache on macOS. In a separate copy the [pip instructions](../../README.md#run-locally) with hashes and binary wheels passed `pip check`. Running `.venv/bin/python -m pytest -q -m 'not browser'` there passed 193, skipped 34 native checks and deselected 76.

On Ubuntu I installed build-essential, clang, libclang-rt-dev, python3-venv and ca-certificates and used uv 0.11.13. Each configuration had its own source directory and environment. The Linux installation used `.venv/bin/python -m playwright install --with-deps --only-shell chromium`. I disconnected the disposable container from the Docker bridge after setup and verified an empty IPv4 routing table. I ran the [same script](../../scripts/check-release.sh) with arguments `gcc`, `clang` and `fallback` in the three directories. Local loopback remained available. The Mac's `gcc` command identifies itself as Apple Clang.

The script checks the lock, dependency consistency and exact pip export offline. The native commands it runs include the following.

```sh
make benchmark
make assessment
make sanitise
.venv/bin/python -m optilearn.train_tutor > build/evaluation.json
.venv/bin/python -m optilearn.fixtures
.venv/bin/python -m optilearn.analysis > build/report.json
.venv/bin/python -m optilearn.analysis --replay < build/report.json > build/replayed.json
.venv/bin/python -m pytest -q
```

The selected compiler matched the recorded manifest. The [paired evaluation](p33-evaluation.json), [synthetic report](p43-synthetic-mixed.json) and report replay matched byte for byte. SHA-256 checks on macOS and Linux gave the same values.

| Generated output under build/ | SHA-256 |
| --- | --- |
| tutor-v1.json | `78ed528f6bc2fc11bf414127a6d9768b646b9e7da20aca77251d36c09fd752b0` |
| synthetic/pair-v1.json | `435bde4af1f9eaa15df0f1a11555f545d54b83c13200077c2858eeac6aa81571` |
| synthetic/pair-v1.csv | `fb2f242118be6a280843b32591d4218fa6a00aa71493517f8821d7474d7c7900` |
| report.json | `5f81a6f6f2a46f684aee8e1362365e39f5b3c0c2e0b0d6072ee012c6c434fcbe` |

The timing tests verify structure, checksums and recomputed statistics, never a speed threshold. The noisy [20-pair capture](p22-captured-a.json) still has a ratio of medians of 0.98118. There is no established speedup. B remains blocked.

## Live inspection and failure recovery

Playwright 1.66.1 used Chromium Headless Shell 161.0.8219.4. On the clean Mac server at 127.0.0.1 port 8003, I checked `/`, `/simulation` and `/report` at 1440×900, 1024×768 and 390×844 with reduced motion. All nine pages returned 200 with no-store and no page-wide overflow. I inspected the desktop C comparison and unselected prediction, tablet simulated-run explanation and optional text permission, and phone report with four complete pairs out of eight. Browser routing recorded no external requests or page errors.

Keyboard checks completed the practice pair, including revision, keep, assembly, B divergence, rule and reset, then eight unaided items through simulated follow-up and withdrawal. Before building, a separate server with `OPTILEARN_TUTOR=local` and only the virtual environment on PATH showed the unavailable selector, neutral question and cleared reason on reload. Keep and reset worked. Browser tests verified the labelled Python fallback and suppressed timing.

The first clean Mac fallback run had one failure, 268 passes and 34 skips. The report test measured 328 px at 320 px before its second stylesheet arrived. Delaying report.css by 350 ms reproduced 328 before load and 320 after load on three trials. The [test](../../tests/test_report_browser.py) now waits for the destination's load event. The same delayed keyboard and table test passed, including expanded details. No layout assertion was relaxed.

## Privacy and dependency review

The focused rerun passed all 72 cases.

```sh
.venv/bin/python -m pytest -q tests/test_database.py tests/test_store.py tests/test_events.py tests/test_study.py tests/test_report.py
```

- [Database checks](../../tests/test_database.py) reopened both schemas from mode 0644 and WAL. Each returned to 0600 and DELETE journalling without changing schema version. [HTTP checks](../../tests/test_simulation.py) exercise independent HTTP-only, SameSite Strict cookies, no-store responses, private file paths and denial during unaided work.
- Existing tests cover opt-in, revocation, deletion, unrelated sessions, model input on failure, safe CSV and unavailable or disputed reviews. Only the fixed synthetic report is served. [Local data limits](../DATA.md) still apply to logs, backups, shared browser profiles and exported text. Use loopback and keep packets private.
- The pip export now includes hashes from uv.lock. Running `uvx --cache-dir .uv-cache pip-audit --disable-pip --no-deps -r requirements-dev.txt --progress-spinner off` checked 23 pinned packages on this Mac with zero skipped and no known findings. This is a point-in-time dependency check. It does not cover system packages, browser binaries or future advisories.
- `git ls-files -ci --exclude-standard` was empty. Ignore probes covered local environments, build outputs, databases, personal downloads and reviewer and marks files. Gitleaks 8.30.1 with redaction scanned ten local commits and a separate Git-visible source copy. No findings. Scanning cannot guarantee absence of secrets. No private files were uploaded.
- `actionlint .github/workflows/ci.yml` passed locally with actionlint 1.7.12. The workflow uses commit-pinned checkout and setup-python, read-only contents permission and no persisted checkout credentials. It uploads no data.

## Subsequent hosted verification

[PR #4](https://github.com/OmerGamie/OptiLearn/pull/4) merged Phase 5 at `3e43611`. The [GitHub Actions run on the PR](https://github.com/OmerGamie/OptiLearn/actions/runs/51041587842) used Linux x86-64. GCC and Clang each passed 28 assessment, 49 sanitiser and 303 full-suite checks. Fallback passed 269 with 34 expected skips. These results cover the Phase 5 revision only.

## Pending

There was no Windows, spoken screen-reader or human usability run. No independent educator review, real retention, learning gain or human reviewer reliability is established. See the [P5.1 review](p51-checks.md) for the earlier accessibility audit.
