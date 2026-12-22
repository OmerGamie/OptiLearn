#!/bin/sh
# From the repository root after locked setup and Chromium installation.
set -eu
export UV_OFFLINE=1 UV_CACHE_DIR=.uv-cache
uv lock --check
uv pip check
uv export --frozen --no-emit-project --no-annotate --no-header > .uv-cache/requirements.txt
cmp requirements-dev.txt .uv-cache/requirements.txt

case "${1:-}" in
    fallback)
        if [ -e build ]; then
            echo "Use a clean checkout without build/ for the fallback suite." >&2
            exit 1
        fi
        exec env PATH="$PWD/.venv/bin" .venv/bin/python -m pytest -q
        ;;
    gcc|clang|cc) export CC="$1" ;;
    *) echo "Usage: sh scripts/check-release.sh cc|gcc|clang|fallback" >&2; exit 2 ;;
esac

make benchmark
make assessment
make sanitise
.venv/bin/python - <<'PY'
import json
import os
from pathlib import Path
import subprocess

compiler = subprocess.check_output([os.environ["CC"], "--version"], text=True).splitlines()[0]
assert json.loads(Path("build/benchmark.json").read_text())["compiler"] == compiler
print(compiler)
PY

.venv/bin/python -m optilearn.train_tutor > build/evaluation.json
cmp docs/evidence/p33-evaluation.json build/evaluation.json
.venv/bin/python -m optilearn.fixtures
.venv/bin/python -m optilearn.analysis > build/report.json
cmp docs/evidence/p43-synthetic-mixed.json build/report.json
.venv/bin/python -m optilearn.analysis --replay < build/report.json > build/replayed.json
cmp build/report.json build/replayed.json
.venv/bin/python -m pytest -q
