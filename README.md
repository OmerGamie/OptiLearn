# OptiLearn

Can a calibration loop read a number once before the loop and still give the same result for every allowed input? Compare two storage contracts using identical C code. Predict correctness and speed separately, follow a Python trace checked against native C when available and write a rule for the next loop you encounter.

![Mission A with both C loops, starting memory and an unanswered prediction](docs/evidence/p51-prediction-1440.png)

[Mission B](docs/evidence/p13-shared-1440.png) · [First difference](docs/evidence/p51-divergence-1440.png) · [Pair results](docs/evidence/p51-results-1024.png) · [Timing plot and assembly](docs/evidence/p51-debrief-1024.png) · [Practice question](docs/evidence/p32-review-390.png) · [Privacy at 200% zoom](docs/evidence/p51-zoom-data.png) · [Design and accessibility review](docs/evidence/p51-checks.md)

## Run locally

Use Python 3.11 or newer. Run commands from the project root. The [release checks](docs/evidence/p52-checks.md) used Python 3.11 on macOS and Ubuntu, both arm64. Setup downloads packages. The standalone practice demo then uses local resources only. It needs no compiler, external service, key or browser automation.

```sh
uv sync --frozen --python 3.11 --cache-dir .uv-cache
.venv/bin/python -m uvicorn optilearn.web:app --host 127.0.0.1 --port 8003
```

Open [the practice lab](http://127.0.0.1:8003/). Enable JavaScript for the guide, text toggle and prediction. Stop the server with Ctrl+C. If port 8003 is occupied, use another local port in both the command and URL.

For pip in a fresh checkout, replace the sync command with the following two commands. The pinned export includes the test dependencies.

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

Build the practice and assessment checks for the full suite. The benchmark target includes `make native`. With no build, native-only cases skip. Install the Playwright browser once per required build. The tests start their own server on a temporary loopback port.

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

The [experimental selector](docs/evidence/p33-review-390.png) can misread a reason. It chooses only an existing question and uses general reflection when uncertain or unavailable. The [held-out comparison](docs/TUTOR.md#paired-evaluation) found macro F1 of 0.700 for the classifier and 0.422 for the rules on 32 synthetic texts. The classifier missed the intended topic on 13 texts, including 12 neutral fallbacks. This small test cannot predict learning outcomes. No external service or key is needed.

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

## Three-minute standalone demo

Start at [the practice lab](http://127.0.0.1:8003/) in a fresh browser session. For keyboard use, Tab moves between groups, arrows change a selection, Space selects and Enter activates buttons. The skip link jumps to the current step. Escape closes the pointer guide or privacy dialogue. After an interrupted save, use the recovery link to check the saved step.

1. **0:00–1:10 · Separate storage.** Compare the highlighted lines and use **Pointer guide** or **Text view** as needed. Predict **Safe**, choose a runtime expectation and confidence, add a brief reason and confirm. Keep the prediction. Step through the indices. Both loops give `[4, 5, 6]`. Open **See debrief**. Every write targets the array, so the separate factor stays unchanged. With native checks, open **Compiler evidence**. The original already reuses the factor on a vector path. Point out the variation before interpreting the ratio.
2. **1:10–2:10 · Shared storage.** Select **Start Mission B**. The listing is identical. Now both pointers lead to the first cell. Predict **Unsafe**, complete the other fields and keep, or try a revision. Choose **One reading**. Both give `[4]` because no later read can reveal the change. Switch to **Three readings**. At **Index 0** both write 4. At **Index 1** the original reads 4 from that cell while the proposal still uses 2. The outputs are `[4, 7, 8]` and `[4, 5, 6]`. A single counterexample rules out safety.
3. **2:10–3:00 · Reflect.** Select **See pair results**. Compare first and final decisions, expand **Review predictions** if useful and write a one-sentence rule about writes and later reads. Choose **Finish practice**, then **Reset and replay** for a fresh pair.

The [paced rehearsal](tests/walkthrough.py) uses synthetic input and scheduled pauses. It checks that the demonstration fits the time budget. No learner timing has been measured.

## Local practice data

Reload in the same browser session to resume a confirmed step. The local SQLite file in `data/` stores ordered practice events, choices, question details and execution references. The first reason can guide local question selection. By default, reasons and the closing rule clear on reload.

Open **Privacy and exports** below the current action to download JSON or CSV, opt into saving future reasons for personal review, erase those reasons or delete the session. Even with saving enabled, a reload hides the text from the page. Your download includes any reasons saved with permission. Reset discards both missions and switches saving off. Downloads remain under your control. Avoid entering personal information. See [retention and the data dictionary](docs/DATA.md).

For a separate deterministic example, run `.venv/bin/python -m optilearn.fixtures`. [Reconstruct the synthetic pair](docs/DATA.md#reproduce-a-synthetic-pair) from the JSON under `build/synthetic/`. No browser, compiler or practice data is needed.

## Scope and contributions

This independent practice prototype has no accounts or study enrolment. The browser shows a historical measurement for checked A. A fresh run requires the CLI. The [mission notes](docs/MISSIONS.md) explain the Python model, C checks and their limits. There is no claim of institutional affiliation, classroom use or learning gain.

The supplied design brief defines the sensor exercise, C examples and rubric criteria. OpenAI Codex implemented the application, authored the interface, illustrations, assessment items, scoring examples, practice questions, rules, synthetic corpus, classifier, event exports, fixtures, synthetic protocol, review workflow, synthetic report, tests and supporting records, and ran the documented checks. No independent educator has reviewed the bank.

[Architecture](docs/ARCHITECTURE.md) · [Decisions](docs/DECISIONS.md) · [Testing](docs/TESTING.md)
