# Developer builds only. Assessment listings have their own test harness.
SOURCES := optilearn/sensor.c optilearn/runner.c
WARNINGS := -std=c11 -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror
SANITISERS := -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer

.PHONY: native sanitise
native:
	mkdir -p build
	cc $(WARNINGS) -O0 -g $(SOURCES) -o build/sensor-check

sanitise:
	mkdir -p build
	cc $(WARNINGS) $(SANITISERS) $(SOURCES) -o build/sensor-sanitised
	cc $(WARNINGS) $(SANITISERS) tests/assessment_runner.c -o build/assessment-sanitised
	OPTILEARN_SANITISE=1 .venv/bin/python -m pytest -q tests/test_native.py tests/test_assessment_native.py

.PHONY: benchmark
benchmark: native
	.venv/bin/python -m optilearn.build_benchmark

.PHONY: assessment
assessment:
	mkdir -p build
	cc $(WARNINGS) -O0 -g tests/assessment_runner.c -o build/assessment-check
	.venv/bin/python -m pytest -q tests/test_assessment.py tests/test_assessment_native.py
