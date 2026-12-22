# OptiLearn

**Can you move a read outside a C loop without changing the result?** In two sensor calibration missions, the code stays identical and the memory layout changes. Predict correctness and speed separately, inspect each write and explain when caching is safe. The exercise is designed for students who know loops and are learning about pointers.

[Three-minute demo](#three-minute-standalone-demo) · [Five-minute technical walkthrough](docs/REVIEW.md) · [Research protocol](docs/RESEARCH.md) · [Release checks](docs/evidence/p62-checks.md)

## Run locally

Use Python 3.11, uv and a browser with JavaScript. From the project root (the extracted `OptiLearn/` directory if using the ZIP), run

```sh
uv sync --frozen --python 3.11 --cache-dir .uv-cache
.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

Open [the practice lab](http://127.0.0.1:8003/). A fresh browser session starts at **Mission A** with no selected answers. Use invented reasons. Choices save locally and explanations are transient by default. Stop with Ctrl+C. If the port is busy, substitute another loopback port in the command and links.

Setup downloads packages. Practice then runs locally without a compiler, model, external service or API key. For the native checks and the historical timing plot, run `make native` with a C11 compiler and reload. [Alternative pip setup](#install-with-pip) · [Clean verification from the archive](docs/REVIEW.md#verify-the-source-package)

![Mission A showing the original and proposed C loops, separate factor storage and the unanswered prediction form](docs/evidence/p51-prediction-1440.png)

*Actual Chromium capture of the initial practice screen.* [First difference](docs/evidence/p51-divergence-1440.png) · [Pair results](docs/evidence/p51-results-1024.png) · [Timing plot and assembly](docs/evidence/p51-debrief-1024.png) · [Phone report](docs/evidence/p51-report-390.png) · [Accessibility review](docs/evidence/p51-checks.md)

## Three-minute standalone demo

**Presenter notes include answers.** Start in a fresh browser session on [Mission A](http://127.0.0.1:8003/). A learner trying the exercise unaided should stop reading here.

| Time | On screen | Ask or explain |
| --- | --- | --- |
| 0:00–0:30 | Compare the highlighted lines. Open **Pointer guide**, then press Escape. Point to the separate factor cell. | “The proposal reads the factor once. Which value would have to stay the same?” |
| 0:30–1:15 | Choose **Safe**, **Uncertain**, confidence **4**, and enter “Only the array changes.” Confirm, read the single question, then **Keep my prediction**. Step through all three indices and choose **See debrief**. | Both finish at `[4, 5, 6]`. Every permitted write misses the separate factor. With C available, open **Compiler evidence**. Both vector loops can reuse the load. The noisy capture establishes no speedup. Without C, point out the Python-only label and unavailable timing. |
| 1:15–2:15 | **Start Mission B**. Point to the shared first cell. Choose **Unsafe**, **Uncertain**, **4**, and enter “The first write changes the next load.” Confirm and keep. Try **One reading**, then **Three readings** and **Index 1**. | “Why did the one-reading test pass?” Both write 4 at index 0. Only the longer example reads the changed cell again. The original adds 4 at index 1 and the proposal adds 2. The results are `[4, 7, 8]` and `[4, 5, 6]`. Timing is blocked. |
| 2:15–3:00 | **See pair results**, expand **Review predictions** for B, enter “Check whether a write can change a later read.” Choose **Finish practice**, then **Reset and replay**. | One counterexample settles B. A stable pointer alone cannot guarantee a stable value. Check that a fresh A has no choices selected. |

Tab moves between controls, arrow keys change the selected option, Space selects and Enter activates a button. The skip link jumps to the current step. After an interrupted save, follow the recovery link to check the saved step. The [paced Chromium rehearsal](docs/TESTING.md#rehearse-the-standalone-demonstration) uses scheduled pauses and synthetic input. Learner completion time is unknown.

## How it works

1. **Inspect and predict.** [FastAPI](optilearn/web.py) renders Jinja templates with the same [C source](optilearn/sensor.c) for both missions. Browser JavaScript handles keyboard focus, memory views and step changes. The server owns the [allowed transitions](optilearn/practice.py).
2. **Commit and reconsider.** A [SQLite transaction](optilearn/store.py) saves the first choice, event and question ID together. Local rules select from a fixed bank by default. A learner can keep the choice or revise once before seeing a trace.
3. **Check and explain.** A [Python reference](optilearn/reference.py) reconstructs each step. A [fixed local runner](optilearn/native.py) checks C agreement when available. Only the developer CLI runs a fresh benchmark. Synthetic study records use a separate database. The [lecturer report](optilearn/analysis.py) uses independent fictional fixtures.

[Architecture and data flow](docs/ARCHITECTURE.md) · [Design decisions](docs/DECISIONS.md) · [Testing](docs/TESTING.md)

## Install with pip

In a fresh directory these commands replace `uv sync`. Then use the same Uvicorn command above.

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: --require-hashes -r requirements-dev.txt
```

## Enable native checks

For a local C11 compiler available as `cc` and Make, run the following from the project root. Repeat after changing either C file.

```sh
make native
build/sensor-check A 3 2 2 3 4
build/sensor-check B 3 2 3 4
```

The [developer build](Makefile) links the displayed loops and a fixed driver into `build/sensor-check`. The server never compiles code. After keeping or revising a prediction, look under **Python reference trace** for [native agreement](docs/evidence/p21-native-divergence-1440.png). If the build is absent or a check fails, the [Python fallback](docs/evidence/p21-fallback-divergence-390.png) explains why and keeps practice available. Reload to retry. The trace itself is never timed.

## Compare speed on A

After native agreement, **See debrief** shows a labelled [captured demo](docs/evidence/p22-captured-a.json) on Apple Silicon. Expand **Compiler evidence** to see how both loops can reuse a load. The plot uses a common millisecond scale. Each band shows the middle half of the batch times, with a vertical line at the median. The table gives the medians and interquartile ranges. The 20-pair sample is noisy and gives no clear winner. B stays blocked even when a single reading matches.

Run a fresh measurement from the project root with the locked Python environment, Make and `cc`. The [procedure](docs/BENCHMARKS.md) describes the fixed inputs, separate optimised build and independent checks.

```sh
make benchmark
.venv/bin/python -m optilearn.benchmark A > build/local-a.json
cat build/local-a.json
```

## Verify

For the [full release matrix](docs/TESTING.md#release-checks), run the fallback suite before creating any builds. For the native test suite alone, use the commands below. The benchmark target includes `make native`. With no build, native-only cases skip. Install the Playwright browser once per required build. The tests start their own server on a temporary loopback port.

```sh
make benchmark
make assessment
.venv/bin/python -m playwright install --only-shell chromium
.venv/bin/python -m pytest -q
```

To reproduce the [Linux workflow](.github/workflows/ci.yml) locally, follow the [release checks](docs/TESTING.md#release-checks). Use `sh scripts/check-release.sh cc` for the default compiler. Run the fallback configuration in a separate unbuilt checkout.

## Practice questions

Confirm a prediction with a reason such as “The pointer stays the same.” The [review step](docs/evidence/p32-review-1440.png) asks one question before the trace. By default, local rules choose a fixed question and use a neutral one when the evidence is unclear. Keep your prediction or revise it once. The question carries no grade.

See [how the rules work](docs/TUTOR.md) for fixed general reflection, a [synthetic developer view](docs/evidence/p32-diagnostic-1024.png) and limitations. The rules work without a trained model.

### Try the experimental local AI selector

After setup, train on the supplied synthetic explanations and start a fresh server.

```sh
.venv/bin/python -m optilearn.train_tutor
OPTILEARN_TUTOR=local .venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

The [experimental selector](docs/evidence/p33-review-390.png) can misread a reason. It chooses only an existing question and uses a neutral fallback when uncertain or unavailable. The [held-out comparison](docs/TUTOR.md#paired-evaluation) found macro F1 of 0.700 for the classifier and 0.422 for the rules on 32 synthetic texts. The classifier missed the intended topic on 13 texts, including 12 neutral fallbacks. This small test cannot predict learning outcomes. No external service or key is needed.

## Synthetic lecturer report

Open [the lecturer report](http://127.0.0.1:8003/report) from the practice footer. Try **Mixed**, expand the exclusions and compare the two unfamiliar tasks with practice and familiar probes. **Partial** has no complete delayed pair. **Complete** and **Empty** exercise the other extremes. All four examples use invented marks independent of local rehearsals. During an active simulation, finish or withdraw before opening the report in that browser.

Choose **Download synthetic JSON** or [inspect the mixed example](docs/evidence/p43-synthetic-mixed.json). Reproduce its tables without starting the server.

```sh
.venv/bin/python -m optilearn.analysis --example mixed
.venv/bin/python -m optilearn.analysis --replay < docs/evidence/p43-synthetic-mixed.json | cmp - docs/evidence/p43-synthetic-mixed.json
```

See the [hand calculation and screenshots](docs/evidence/p43-checks.md) and [analysis rules](docs/RESEARCH.md#reading-the-synthetic-report). Practice includes prompts and a chance to revise. Its accuracy cannot establish unaided transfer or learning.

## Synthetic study dry run

[Start a local rehearsal](http://127.0.0.1:8003/simulation) after setup and training. Use invented responses only. Free practice stays the default. The dry run uses the experimental model or fixed reflection according to its saved assignment. If the model is missing, targeted practice falls back to neutral questions.

Use separate browser profiles for separate simulated learners. Work through the [baseline](docs/evidence/p42-baseline-1440.png), sensor practice and immediate tasks. Check [day 20](docs/evidence/p42-clock-1024.png), then advance the simulated clock to day 21 for [follow-up](docs/evidence/p42-delayed-390.png). No real delay, recruitment or learning gain is implied. An active run resumes in that browser. Use **Dry run data** to erase it.

See the [proposed protocol and research sources](docs/RESEARCH.md), [blinded review commands](docs/RESEARCH.md#blinded-review-rehearsal) and [data boundaries](docs/DATA.md#synthetic-dry-run). To check the research package, [recover one fictional learner’s score](docs/RESEARCH.md#recover-one-delayed-score) and [recalculate the timing statistics](docs/BENCHMARKS.md#check-the-raw-pairs). The [verification record](docs/evidence/p61-checks.md) distinguishes these exercises from a study with learners.

## Lecturer materials

The [curriculum map and key](docs/CURRICULUM.md) cover a baseline, familiar retention probes and two unfamiliar transfer forms. Each pair includes a valid and an invalid proposal. The [0–3 rubric](docs/RUBRIC.md) awards only the decision point automatically. Reasoning requires human review. These files contain answers and stay outside the practice interface. Only the synthetic dry run delivers assessment items. See the [independent Python and C checks](docs/evidence/p31-checks.md).

## Local practice data

Reload in the same browser session to resume a confirmed step. The local SQLite file in `data/` stores ordered practice events, choices, question details and execution references. The first reason can guide local question selection. By default, reasons and the closing rule clear on reload.

Open **Privacy and exports** below the current action to download JSON or CSV, opt into saving future reasons for personal review, erase those reasons or delete the session. Even with saving enabled, a reload hides the text from the page. Your download includes any reasons saved with permission. Reset discards both missions and switches saving off. Downloads remain under your control. Avoid entering personal information. See [retention and the data dictionary](docs/DATA.md).

For a separate deterministic example, run `.venv/bin/python -m optilearn.fixtures`. [Reconstruct the synthetic pair](docs/DATA.md#reproduce-a-synthetic-pair) from the JSON under `build/synthetic/`. No browser, compiler or practice data is needed.

## Limitations

- This independent local prototype covers one transformation, fixed C11 listings and bounded inputs. It has no accounts, public service, arbitrary code execution or institutional affiliation. The source includes lecturer keys. Keep it separate from an unaided assessment.
- The Python trace illustrates source-level behaviour. Agreement on tested inputs cannot prove safety. The [A timing capture](docs/BENCHMARKS.md#captured-observation) has a noisy original/proposed ratio of medians of 0.98118. Other machines and inputs can behave differently.
- The optional selector was evaluated on authored synthetic text. The [study](docs/RESEARCH.md) uses simulated time and invented data. There is no independent educator review, classroom deployment, real retention measurement or evidence of learning gain.
- [Keyboard and accessibility checks](docs/evidence/p51-checks.md) cover specific browsers and layouts. Spoken screen-reader output and usability with learners remain unverified. Local records are unencrypted. Session cookies and file permissions are insufficient for real research.

## Contributions and AI assistance

The supplied design brief defined the learning question, sensor scenario, canonical C loops, contracts and rubric criteria. The project owner directed the staged work and set the review and release boundaries. OpenAI Codex implemented the application and native tooling, produced the interface and illustrations, drafted the assessment bank, questions, synthetic examples, local classifier, research protocol and documentation, and ran the recorded checks. The ratings in the example report are invented. No independent author, educator or institutional endorsement is implied.
