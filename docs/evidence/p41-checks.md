# P4.1 verification · 20 December 2026

The initial working tree was clean on `main` at `2a25cce`. Phase 3, including `4132e6d`, was already merged. All test inputs and captures were synthetic. Development material, local SQLite files, downloads and build products remain outside version control.

Verified on macOS 27.2 (26B123), arm64, Apple Clang 21.0.0, CPython 3.11.4, uv 0.11.13, Playwright 1.66.1 and Chromium Headless Shell 161.0.8219.4. A disposable headless Chrome 159 profile was also used for keyboard zoom checks.

## Commands and results

```sh
git status -sb
git branch -avv
git log -5 --oneline
uv sync --frozen --python 3.11 --cache-dir .uv-cache
uv lock --check --offline --cache-dir .uv-cache
uv pip check --cache-dir .uv-cache
make benchmark
make assessment
make sanitise
.venv/bin/python -m optilearn.train_tutor > build/p41-evaluation.json
cmp build/p41-evaluation.json docs/evidence/p33-evaluation.json
.venv/bin/python -m playwright install --only-shell chromium
.venv/bin/python -m optilearn.fixtures
shasum -a 256 build/synthetic/pair-v1.*
.venv/bin/python -m pytest -q tests/test_events.py
OPTILEARN_CAPTURE=p41 .venv/bin/python -m pytest -q tests/test_events.py tests/test_mission.py -k 'test_events or data_controls or private_exports'
.venv/bin/python -m pytest -q
git diff --check
```

| Scope | Observed |
| --- | --- |
| Locked environment and native builds | Dependency checks passed. Both practice builds and the item harness compiled. 28 assessment tests passed, including the 512 comparisons. The sanitiser suite passed all 49 tests under ASan and UBSan. |
| Local selector | Training reproduced the [P3.3 report](p33-evaluation.json) byte for byte. Local inference and low-confidence fallback ran in Chromium. The classifier remains experimental. |
| Focused checks | 31 event tests and five HTTP/browser cases passed. 36 passed together. |
| Full suite | **243 passed**, no skips. Includes the existing keyboard pair, long explanation, delayed and dropped response, refresh, empty data, retry, assessment isolation and benchmark gates. |
| Source-only fallback | **209 passed, 34 skipped**. All skips were C-dependent. The unbuilt copy had no compiler on PATH and no local database, ignored handoff or model. |

The original sandboxed browser install stalled. Repeating the command with access to the browser cache succeeded and the stalled process was stopped. The initial Chrome zoom preference left the CSS width at 1440. Setting the disposable profile's per-partition zoom to 200% produced the measured 720×450 viewport before testing. No mandatory gate remains open.

### Reproduction and failure cases

The [documented replay](../DATA.md#reproduce-a-synthetic-pair) printed `9 Unsafe Safe keep True`. The first A choice was preserved through revision, B was kept and the closing rule was completed. Two consecutive generations produced identical SHA-256 values.

| Fixture | SHA-256 |
| --- | --- |
| JSON | `435bde4af1f9eaa15df0f1a11555f545d54b83c13200077c2858eeac6aa81571` |
| CSV | `fb2f242118be6a280843b32591d4218fa6a00aa71493517f8821d7474d7c7900` |

- [Event checks](../../tests/test_events.py) reconstructed a live-format pair after restart, four concurrent first submissions and repeated later actions. A deliberately failed reset rolled back the snapshot, consent and events together. Version 1 migration preserved both missions and identified recovered records. Unknown database versions, invalid streams, missing fields and stale attempts were rejected.
- Formula-like strings including control characters, quotes and line breaks round-tripped through the encoded CSV cells. Opt-out removed the synthetic markers from SQLite and any remaining sidecars. Re-enabling and retrying could not recover them. Another session's authorised text remained intact. Deletion removed the selected session's rows from all three tables.
- [Browser checks](../../tests/test_mission.py) downloaded both formats before and after withdrawal, refused unrelated cookies, invalid purposes and stale grants, and tested cancelling and confirming deletion. The permission control needed extra spacing above its keyboard focus ring. The updated phone and tablet views were recaptured.

### Live inspection

```sh
OPTILEARN_TUTOR=local .venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

At [the loopback lab](http://127.0.0.1:8003/) a fresh Chromium context completed each pair at 1440×900, 1024×768, 390×844 and 720×450. The initial [prediction](p41-prediction-1440.png) labelled synthetic training. Enabling personal export, revising A, keeping B after a low-confidence fallback and finishing produced nine replayable events at each size. Captured timing appeared only for checked A. B remained blocked at [the first difference](p41-divergence-1440.png). The [summary](p41-results-1024.png) preserved the first and final decisions.

The [tablet](p41-privacy-1024.png) and [phone](p41-privacy-390.png) dialogs show the withdrawal action. The final rule never appeared in the download. After withdrawal the live database scan found no synthetic first-reason marker. The final Uvicorn run logged 64 POST requests and none of the three distinct markers for the first reason, revision or rule. The server was stopped after inspection. At 200% zoom, the full keyboard exercise, replay and privacy changes passed with a document width of 720 CSS pixels.

### Unbuilt source copy

```sh
work=$(mktemp -d /private/tmp/optilearn-p41.XXXXXXXX)
git ls-files -co --exclude-standard -z | tar -cf - --null -T - | tar -xf - -C "$work"
uv sync --directory "$work" --frozen --python 3.11 --offline --cache-dir "$PWD/.uv-cache"
cd "$work"
env PATH="$PWD/.venv/bin" .venv/bin/python -m pytest -q -rs
```

Linux, GNU GCC, physical phones, assistive technology and third-party spreadsheet applications remain unverified. CSV checks used a standards-based parser. Application erasure cannot cover downloaded copies or external backups. The noisy 0.98118 timing ratio establishes no speedup. No institutional approval, independent educator review or learning gain is claimed.
