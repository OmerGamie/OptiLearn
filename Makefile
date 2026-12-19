# Developer builds only. All targets use the same sensor listing.
SOURCES := optilearn/sensor.c optilearn/runner.c
WARNINGS := -std=c11 -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror

.PHONY: native sanitise
native:
	mkdir -p build
	cc $(WARNINGS) -O0 -g $(SOURCES) -o build/sensor-check

sanitise:
	mkdir -p build
	cc $(WARNINGS) -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer $(SOURCES) -o build/sensor-sanitised
	OPTILEARN_SANITISE=1 .venv/bin/python -m pytest -q tests/test_native.py

.PHONY: benchmark
benchmark: native
	.venv/bin/python -m optilearn.build_benchmark
