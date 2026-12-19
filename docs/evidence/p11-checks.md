# P1.1 verification · 19 December 2026

## Environment

- macOS 27.2 build 26B123, Darwin 27.2.0 arm64. CPython 3.11.4 selected explicitly. The default Python 3.14.2 was outside this run.
- uv 0.11.13, pip 23.1.2 in the separate fallback environment. FastAPI 0.168.3, Pydantic 2.14.4, Jinja2 3.1.6, Pygments 2.21.0, Uvicorn 0.58.0, pytest 9.2.0 and Playwright 1.66.1. [Full lock](../../uv.lock) and [pip export](../../requirements-dev.txt).
- Chrome Headless Shell 161.0.8219.4, Playwright build 1260. Additional zoom inspection in installed headless Chrome 159 with a temporary profile. Apple Clang 21.0.0 present, no compilation performed.
- Existing project folder with the prompt kit. `git status --short --branch` reported no Git repository. No revision or branch is claimed.

## Executed checks

| Command or procedure | Observed result |
| --- | --- |
| `sw_vers`, `uname -smr`, `python3.11 -VV`, `uv --version`, `clang --version` | Environment as recorded above |
| `uv sync --cache-dir .uv-cache --python 3.11`, then `uv sync --frozen --python 3.11 --cache-dir .uv-cache` | Lock generated and frozen sync succeeded. 23 packages installed for this platform. |
| `uv lock --check --offline --cache-dir .uv-cache` and `uv pip check --cache-dir .uv-cache` | Lock current and installed dependencies compatible |
| `.venv/bin/python -m playwright install --only-shell chromium` | Matching browser installed |
| `.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8000` | Server started. Chromium loaded `GET /` and local assets successfully. |
| `OPTILEARN_CAPTURE=1 .venv/bin/python -m pytest -q` | **34 passed** in 3.81 s, comprising 24 reference cases and 10 browser cases |
| `env PATH="$PWD/.venv/bin" .venv/bin/python -m pytest -q` | 34 passed in 3.39 s with compilers off PATH |
| Fresh temporary `python3.11 -m venv`, then its `python -m pip install --no-cache-dir --disable-pip-version-check --only-binary=:all: -r requirements-dev.txt` and `python -m pytest -q` | 34 passed in 6.63 s using the same browser installation |

Durations above are test suite durations. No loop timings were measured.

## Observed Python simulation

The [reviewer command](../MISSIONS.md#reproduce-the-python-simulation) printed the following output. Each block starts with the original and candidate outputs and first different index. Subsequent rows give the original's index, reading, source, addend and write.

```text
(4, 5, 6) (4, 5, 6) None
0 2 *factor 2 4
1 3 *factor 2 5
2 4 *factor 2 6
(4, 7, 8) (4, 5, 6) 1
0 2 *factor 2 4
1 3 *factor 4 7
2 4 *factor 4 8
```

The tests also checked empty runs with no steps or cached read, a single reading of 2 yielding 4 under both contracts with factor 2, zero as a real cached value, length eight, invalid lengths and out-of-range or non-integer data. [Reasoning about the contracts](../MISSIONS.md) explains the scope of these examples.

## Browser and visual inspection

The captures below show the untouched prediction page using authored inputs. No participant records were used.

- [1440×900](p11-1440.png) and [1024×768](p11-1024.png) show the code and memory on the left. The whole confirmation button is visible on the right.
- [390×844](p11-390.png) is a full-page capture from that viewport. The signatures break at parameter boundaries, and the prediction follows memory. A 320×568 layout check also passed.
- At 200% Chrome zoom, the observed 1440×900 window reflowed to a 720×450 CSS viewport with a document width of 720. Direct viewport captures showed the code, controls and selected option. Confirmation remained reachable after scrolling. The first full-page capture at this zoom cropped content, so the inspection used viewport captures and measured bounds.
- A final Playwright check against the running server on port 8000 returned HTTP 200 at all three target sizes. The guide opened and closed, the text view showed the length, and confirmation and reset both worked.
- Playwright completed the preview by keyboard, checked guide focus restoration, headers, memory text, radio choices, blank submission, reset and reload. A held script kept the choice hidden until ready. An aborted script offered a working retry. No initial verdict, solved array, hidden trace or external asset was found. Confirmation generated no network request.

## Issues and limits

The initial sandbox blocked PyPI DNS and the local server bind. Approved retries succeeded. Early renders showed a partly off-screen tablet action and clipped phone signatures. Spacing and wrapping were corrected before the saved captures. The headers now expand inline, and form navigation is blocked while controls initialise. No automated check remained failing.

Linux, other Python versions, Safari, Firefox, physical phones and screen-reader testing remain unverified. This slice has no long-response field, learner trace, divergence view, result view or native fallback path to exercise. Those checks remain pending as their features arrive. No native correctness, performance or educational effect is inferred.
