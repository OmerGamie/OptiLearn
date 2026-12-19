"""Fixed-input, developer-only measurement and reporting for sensor A."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import platform
from statistics import median, quantiles

from . import native
from .missions import EXAMPLES, SENSOR_A
from .reference import Storage

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
PAIRS = 20
N = 16384


def identifiers() -> dict[str, str]:
    paths = ("optilearn/sensor.c", "optilearn/benchmark.c", "build/sensor.s", "build/sensor-bench")
    return {path: sha256((ROOT / path).read_bytes()).hexdigest() for path in paths}


def distribution(values: list[int | float]) -> dict:
    q1, _, q3 = quantiles(values, method="inclusive")
    return dict(median=median(values), q1=q1, q3=q3, iqr=q3 - q1)


def summarise(pairs: list[dict], resolution_ns: int) -> dict:
    original = [p["original_ns"] for p in pairs]
    candidate = [p["candidate_ns"] for p in pairs]
    flags = []
    if min(original + candidate) < max(1_000_000, 100 * resolution_ns):
        flags.append("Short or resolution-limited batches")
    a, b = distribution(original), distribution(candidate)
    ratios = None
    if min(original + candidate) > 0:
        ratios = distribution([x / y for x, y in zip(original, candidate, strict=True)])
    if any(d and d["iqr"] > 0.1 * d["median"] for d in (a, b, ratios)):
        flags.append("Noisy measurements")
    return dict(original_ns=a, candidate_ns=b, paired_ratios=ratios, flags=flags,
                original_over_candidate=a["median"] / b["median"] if ratios else None)


def parse_batches(reply: bytes) -> dict:
    lines = reply.splitlines()
    if len(lines) != PAIRS + 1 or any(not token.isdigit() for token in reply.split()):
        raise ValueError("Invalid benchmark output")
    n, calls, resolution = map(int, lines[0].split())
    if n != N or not 256 <= calls <= 65536 or calls & (calls - 1) or resolution < 1:
        raise ValueError("Unexpected benchmark setup")
    expected = sum((17 * i + 2) % 100 for i in range(n)) + n * calls * 2
    pairs = []
    for i, line in enumerate(lines[1:]):
        first, a, b, check_a, check_b = map(int, line.split())
        if first != i % 2 or check_a != expected or check_b != expected or max(a, b) > 30_000_000_000:
            raise ValueError("Invalid pair")
        pairs.append(dict(first="candidate" if first else "original", original_ns=a, candidate_ns=b,
                          original_checksum=check_a, candidate_checksum=check_b))
    return dict(clock="CLOCK_MONOTONIC", resolution_ns=resolution, units="ns per batch",
                readings=n, initial="(17*i + 2) % 100", factor=2, calls_per_batch=calls,
                warmup_calls=256, pair_count=len(pairs), expected_checksum=expected,
                pairs=pairs, summary=summarise(pairs, resolution))


def measure(mission: str) -> dict:
    if mission != SENSOR_A.letter or SENSOR_A.storage is not Storage.SEPARATE:
        raise ValueError("Only separate storage is eligible")
    for _, values in EXAMPLES:
        result = native.check(values, storage=SENSOR_A.storage, factor=SENSOR_A.factor)
        if result.first_divergence is not None:
            raise ValueError("Unequal outputs")
    build = json.loads((BUILD / "benchmark.json").read_text())
    if (not isinstance(build, dict) or build.get("sha256") != identifiers()
            or not all(isinstance(build.get(k), str) and build[k] for k in ("compiler", "flags", "target"))
            or "-O2" not in build["flags"].split()):
        raise ValueError("Stale or incomplete build")
    captured = datetime.now(timezone.utc).isoformat(timespec="seconds")
    raw = native._run(BUILD / "sensor-bench", ["A"], 30)
    os_name = platform.system() + " " + platform.release()
    if platform.system() == "Darwin":
        os_name = "macOS " + platform.mac_ver()[0]
    return dict(mission=SENSOR_A.id, captured_utc=captured, os=os_name,
                architecture=platform.machine(), build=build, **parse_batches(raw))


# The annotations describe this reviewed capture alone. Never substitute a local run.
SAMPLE = ROOT / "docs/evidence/p22-captured-a.json"
SAMPLE_SHA256 = "b1b2a16b81234fb02f70bf8041a6434c6618bb568114b530143ef39292873fb2"


def captured_demo() -> dict | None:
    try:
        raw = SAMPLE.read_bytes()
        if sha256(raw).hexdigest() != SAMPLE_SHA256:
            return None
        report = json.loads(raw)
        for name in ("optilearn/sensor.c", "optilearn/benchmark.c"):
            if sha256((ROOT / name).read_bytes()).hexdigest() != report["build"]["sha256"][name]:
                return None
        return report
    except OSError:
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mission", choices=["A", "B"])
    args = parser.parse_args()
    if args.mission == "B":
        parser.exit(2, "Blocked. B changes results for permitted inputs even when one reading matches.\n")
    try:
        report = measure(args.mission)
    except (native.NativeError, OSError, ValueError):
        parser.exit(1, "Timing unavailable. Check native agreement and rerun make benchmark.\n")
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
