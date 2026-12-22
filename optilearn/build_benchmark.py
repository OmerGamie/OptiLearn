"""Developer-only build. Assemble the exact listing retained for inspection."""

import json
import os
import subprocess

from .benchmark import BUILD, identifiers


def cc(*args: str) -> str:
    return subprocess.run(
        [os.environ.get("CC", "cc"), *args], check=True, stdout=subprocess.PIPE, text=True, timeout=30
    ).stdout.strip()


def main() -> None:
    flags = "-std=c11 -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror -O2 -fno-lto"
    cc(*flags.split(), "-S", "optilearn/sensor.c", "-o", "build/sensor.s")
    cc("-c", "build/sensor.s", "-o", "build/sensor.o")
    cc(*flags.split(), "optilearn/benchmark.c", "build/sensor.o", "-o", "build/sensor-bench")
    manifest = dict(compiler=cc("--version").splitlines()[0], target=cc("-dumpmachine"),
                    flags=flags, sha256=identifiers())
    (BUILD / "benchmark.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
