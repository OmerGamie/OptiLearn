"""Independent arithmetic checks for both the reviewed capture and a fresh run."""

from fractions import Fraction
from hashlib import sha256
import json
import subprocess
import sys

import pytest

from optilearn import benchmark, native
from optilearn.reference import Storage, compare


def verify_report(report):
    assert report["mission"] == "sensor-a-v1"
    assert report["clock"] == "CLOCK_MONOTONIC" and report["resolution_ns"] > 0
    assert report["units"] == "ns per batch"
    assert all(report[k] for k in ("captured_utc", "architecture", "os"))
    build = report["build"]
    assert build["compiler"] and build["target"]
    assert {"-O2", "-fno-lto"} <= set(build["flags"].split())
    assert report["readings"] == 16384 and report["factor"] == 2
    assert report["warmup_calls"] == 256
    calls = report["calls_per_batch"]
    assert calls in {2**k for k in range(8, 17)}
    # Independent of the C initialiser, accumulate the repeating sequence by addition.
    value = 2
    checksum = 0
    for _ in range(16384):
        checksum += value + 2 * calls
        value = (value + 17) % 100
    assert checksum == report["expected_checksum"]
    pairs = report["pairs"]
    assert len(pairs) == report["pair_count"] == 20
    for i, pair in enumerate(pairs):
        assert pair["first"] == ("original", "candidate")[i % 2]
        assert pair["original_checksum"] == pair["candidate_checksum"] == checksum
    stats = report["summary"]

    def check(key, values):
        # For 20 sorted entries the quartiles lie at indices 4.75, 9.5 and 14.25.
        v = sorted(map(Fraction, values))
        q1 = (v[4] + 3 * v[5]) / 4
        med = (v[9] + v[10]) / 2
        q3 = (3 * v[14] + v[15]) / 4
        expected = dict(q1=float(q1), median=float(med), q3=float(q3), iqr=float(q3 - q1))
        assert stats[key] == pytest.approx(expected, rel=1e-12, abs=1e-15)
        return med

    a = [p["original_ns"] for p in pairs]
    b = [p["candidate_ns"] for p in pairs]
    ma, mb = check("original_ns", a), check("candidate_ns", b)
    if min(a + b) > 0:
        check("paired_ratios", [Fraction(x, y) for x, y in zip(a, b, strict=True)])
        assert stats["original_over_candidate"] == pytest.approx(float(ma / mb))
    else:
        assert stats["original_over_candidate"] is None and stats["flags"]


def test_captured_report_and_assembly():
    report = benchmark.captured_demo()
    verify_report(report)
    assert report["summary"]["flags"] == ["Noisy measurements"]
    assembly = benchmark.SAMPLE.with_name("p22-sensor-arm64.s").read_bytes()
    assert sha256(assembly).hexdigest() == report["build"]["sha256"]["build/sensor.s"]


def test_historical_worksheet_distinguishes_two_ratios():
    # Fixed observations for this capture only. Never constrain a fresh measurement.
    report = json.loads(benchmark.SAMPLE.read_bytes())
    pairs = report["pairs"]
    assert report["calls_per_batch"] == 4096
    assert report["expected_checksum"] == 135028708
    original = sorted(p["original_ns"] for p in pairs)
    candidate = sorted(p["candidate_ns"] for p in pairs)
    assert sum(original[9:11]) / 2 == 3518500
    assert sum(candidate[9:11]) / 2 == 3586000
    ratios = sorted(p["original_ns"] / p["candidate_ns"] for p in pairs)
    assert round(sum(original[9:11]) / sum(candidate[9:11]), 5) == 0.98118
    assert round(sum(ratios[9:11]) / 2, 5) == 0.99233


def test_invalid_or_missing_capture(tmp_path, monkeypatch):
    path = tmp_path / "capture.json"
    monkeypatch.setattr(benchmark, "SAMPLE", path)
    assert benchmark.captured_demo() is None
    path.write_text("{}")
    assert benchmark.captured_demo() is None


def cli(mission):
    return subprocess.run([sys.executable, "-m", "optilearn.benchmark", mission],
                          capture_output=True, timeout=40)


def test_live_report():
    if not (benchmark.BUILD / "sensor-bench").exists() or not native._RUNNER.exists():
        pytest.skip("Run make benchmark for a live report")
    result = cli("A")
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    verify_report(report)
    assert report["build"]["sha256"] == benchmark.identifiers()


def test_shared_blocked_before_any_launch(monkeypatch):
    assert compare([2], storage=Storage.SHARED).first_divergence is None
    monkeypatch.setattr(native, "_run", lambda *args: pytest.fail("unexpected launch"))
    with pytest.raises(ValueError):
        benchmark.measure("B")
    result = cli("B")
    assert result.returncode == 2 and not result.stdout and b"Blocked" in result.stderr


def test_driver_rejects_other_arguments():
    driver = benchmark.BUILD / "sensor-bench"
    if not driver.exists():
        pytest.skip("Run make benchmark for the C driver")
    for args in ([], ["B"], ["B", "1"], ["A", "1"]):
        result = subprocess.run([driver, *args], capture_output=True, timeout=2)
        assert result.returncode == 2 and not result.stdout


def test_failed_native_check_never_times(monkeypatch, tmp_path):
    monkeypatch.setattr(native, "_RUNNER", tmp_path / "missing")
    with pytest.raises(native.NativeError, match="unavailable"):
        benchmark.measure("A")
    monkeypatch.setattr(native, "_execute", lambda args: b"wrong")
    with pytest.raises(native.NativeError, match="did not match"):
        benchmark.measure("A")


def test_stale_manifest_stops_before_timing(tmp_path, monkeypatch):
    monkeypatch.setattr(benchmark, "BUILD", tmp_path)
    monkeypatch.setattr(native, "check", compare)
    monkeypatch.setattr(native, "_run", lambda *args: pytest.fail("unexpected launch"))
    monkeypatch.setattr(benchmark, "identifiers", lambda: {"binary": "changed"})
    (tmp_path / "benchmark.json").write_text('{"sha256": {}}')
    with pytest.raises(ValueError, match="Stale"):
        benchmark.measure("A")


def test_reject_bad_batch_replies():
    line = b"0 1000000 1000000 135028708 135028708\n"
    data = b"16384 4096 1000\n" + (line + b"1" + line[1:]) * 10
    assert not benchmark.parse_batches(data)["summary"]["flags"]
    for bad in (data[:-50], data + b"extra", data.replace(b"135028708", b"0", 1),
                data.replace(b"4096", b"4095"), data.replace(line, b"1" + line[1:], 1),
                data.replace(b"1000000", b"-2", 1), b"\xff"):
        with pytest.raises(ValueError):
            benchmark.parse_batches(bad)


def test_noise_and_resolution_flags():
    pairs = [dict(original_ns=3_000_000, candidate_ns=3_000_000)] * 10
    pairs += [dict(original_ns=6_000_000, candidate_ns=3_000_000)] * 10
    assert benchmark.summarise(pairs, 1)["flags"] == ["Noisy measurements"]
    assert benchmark.summarise(pairs[:10], 50_000)["flags"] == ["Short or resolution-limited batches"]
    pairs[0] = dict(original_ns=3_000_000, candidate_ns=0)
    summary = benchmark.summarise(pairs, 1)
    assert len(summary["flags"]) == 2
    assert summary["original_over_candidate"] is summary["paired_ratios"] is None
