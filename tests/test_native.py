"""Differential checks require make native. Process failure tests run without C."""

import os
from random import Random
import subprocess
import sys

import pytest

from optilearn import native
from optilearn.reference import Storage, compare


@pytest.fixture
def runner(monkeypatch):
    if os.getenv("OPTILEARN_SANITISE") == "1":
        path = native._RUNNER.with_name("sensor-sanitised")
        assert path.is_file()
        monkeypatch.setattr(native, "_RUNNER", path)
    elif not native._RUNNER.exists():
        pytest.skip("Run make native for the C checks")
    return native._RUNNER


@pytest.mark.parametrize("storage", list(Storage))
def test_examples_and_boundaries(runner, storage):
    for readings, value in [
        ([], 0), ([], 99), ([2], 2), ([0, 99], 0), ([99, 0], 99),
        ([99] * 8, 99), ([0] * 8, 99), ([2, 3, 4], 2),
    ]:
        factor = value if storage is Storage.SEPARATE else None
        result = native.check(readings, storage=storage, factor=factor, n=len(readings))
        assert result == compare(readings, storage=storage, factor=factor)
        if not readings:
            assert result.candidate.cached is None
            assert result.original.output == result.candidate.output == ()
        if readings == [2]:
            assert result.original.output == result.candidate.output == (4,)
        if readings == [2, 3, 4]:
            assert result.candidate.output == (4, 5, 6)
            if storage is Storage.SEPARATE:
                assert result.original.output == (4, 5, 6)
                assert result.first_divergence is None
            else:
                assert result.original.output == (4, 7, 8)
                assert result.first_divergence == 1


def test_seeded_differential(runner):
    rng = Random(20261219)
    for case in range(128):
        readings = tuple(rng.randrange(100) for _ in range(case % 9))
        for storage in Storage:
            factor = rng.randrange(100) if storage is Storage.SEPARATE else None
            expected = compare(readings, storage=storage, factor=factor)
            actual = native.check(readings, storage=storage, factor=factor)
            assert actual == expected, (case, storage, readings, factor)


@pytest.mark.parametrize("arguments", [
    [], ["A"], ["A", "0"], ["B", "0", "2"], ["C", "0"], ["A", "0", "100"],
    ["B", "-1"], ["B", "9"] + ["0"] * 9, ["B", "2", "1"], ["B", "1", "0", "0"],
    *[["B", "1", arg] for arg in ("", "-1", "+1", "00", " 1", "2\n", "1.0", "100", "9" * 500)],
])
def test_runner_rejects_malformed_argv(runner, arguments):
    result = subprocess.run([runner, *arguments], timeout=2, capture_output=True)
    assert result.returncode == 2
    assert not result.stdout
    assert result.stderr.startswith(b"Expected A n")


def test_invalid_input_never_launches(monkeypatch):
    monkeypatch.setattr(native, "_execute", lambda args: pytest.fail("unexpected launch"))
    for values, storage, factor, n in [
        ([0] * 9, Storage.SHARED, None, None), ([True], Storage.SHARED, None, None),
        ([2], Storage.SHARED, None, 0), ([2], Storage.SHARED, 2, None),
        ([], Storage.SEPARATE, None, None), ([0], Storage.SEPARATE, -1, None),
        (["0"], Storage.SHARED, None, None), ([], "A", 2, None),
        ([100], Storage.SHARED, None, None), ([1], Storage.SEPARATE, False, None),
    ]:
        with pytest.raises(ValueError):
            native.check(values, storage=storage, factor=factor, n=n)


def test_missing_executable(tmp_path, monkeypatch):
    monkeypatch.setattr(native, "_RUNNER", tmp_path / "missing")
    with pytest.raises(native.NativeError, match="unavailable"):
        native.check([], storage=Storage.SHARED)


@pytest.mark.parametrize("code, message", [
    ("import time; time.sleep(10)", "timed out"),
    ("import os, time; os.close(1); os.close(2); time.sleep(10)", "timed out"),
    ("print('x' * 200000)", "exceeded"),
    ("import sys; sys.stderr.write('x' * 200000)", "reported an error"),
    ("raise SystemExit(3)", "failed"),
    ("print('malformed')", "did not match"),
    ("import os; os.write(1, bytes([255]))", "did not match"),
])
def test_faults_in_child_process(tmp_path, monkeypatch, code, message):
    stub = tmp_path / "stub"
    stub.write_text(f"#!{sys.executable}\n{code}\n")
    stub.chmod(0o700)
    monkeypatch.setattr(native, "_RUNNER", stub)
    if "sleep" in code:
        monkeypatch.setattr(native, "_TIMEOUT", 0.2)
    with pytest.raises(native.NativeError, match=message):
        native.check([], storage=Storage.SHARED)


def test_matching_final_arrays_do_not_excuse_wrong_steps(runner, monkeypatch):
    reply = native._execute(["B", "3", "2", "3", "4"])
    for field, wrong in [
        (b"candidate 2", b"candidate 4"), (b"1 *factor 4", b"1 *factor 2"),
        (b"1 cached 2", b"1 *factor 2"), (b"4 3 4 4 7 4", b"4 3 4 4 5 4"),
        (b"first 1", b"first -"),
    ]:
        assert field in reply
        monkeypatch.setattr(native, "_execute", lambda args: reply.replace(field, wrong))
        with pytest.raises(native.NativeError, match="did not match"):
            native.check([2, 3, 4], storage=Storage.SHARED)
