"""Check bounded Python traces against the local C11 correctness build."""

import os
from pathlib import Path
from selectors import DefaultSelector, EVENT_READ
import subprocess
import time

from .reference import MAX_LENGTH, Comparison, Storage, compare

_RUNNER = Path(__file__).resolve().parents[1] / "build" / "sensor-check"
_TIMEOUT = 2.0
_MAX_BYTES = 2048


class NativeError(RuntimeError):
    """Safe, fixed explanations for the practice view."""


def _read_reply(child: subprocess.Popen[bytes], deadline: float) -> bytes:
    """Drain both pipes under one deadline, allowing one byte to detect overflow."""
    output = bytearray()
    with DefaultSelector() as selector:
        selector.register(child.stdout, EVENT_READ)
        selector.register(child.stderr, EVENT_READ)
        while selector.get_map():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise NativeError("The C check timed out.")
            for key, _ in selector.select(remaining):
                block = os.read(key.fd, _MAX_BYTES + 1 - len(output))
                if not block:
                    selector.unregister(key.fd)
                elif key.fileobj is child.stderr:
                    raise NativeError("The C runner reported an error.")
                else:
                    output.extend(block)
                    if len(output) > _MAX_BYTES:
                        raise NativeError("The C output exceeded its limit.")
    if child.wait(timeout=max(0, deadline - time.monotonic())):
        raise NativeError("The C runner failed.")
    return bytes(output)


def _execute(arguments: list[str]) -> bytes:
    return _run(_RUNNER, arguments, _TIMEOUT)


def _run(binary: Path, arguments: list[str], timeout: float) -> bytes:
    deadline = time.monotonic() + timeout
    try:
        with subprocess.Popen(
            [str(binary), *arguments],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        ) as child:
            try:
                return _read_reply(child, deadline)
            finally:
                if child.poll() is None:
                    child.kill()
    except subprocess.TimeoutExpired as exc:
        raise NativeError("The C check timed out.") from exc
    except FileNotFoundError as exc:
        raise NativeError("The C runner is unavailable.") from exc
    except OSError as exc:
        raise NativeError("Could not run the C check.") from exc


def _transcript(result: Comparison) -> bytes:
    """The entire canonical reply is determined by the independent reference."""
    lines = []
    for name, run in (("original", result.original), ("candidate", result.candidate)):
        lines.append(f"{name} {run.cached if run.cached is not None else '-'}")
        for step in run.steps:
            fields = (step.index, step.source, step.addend, *step.before, *step.after)
            lines.append(" ".join(map(str, fields)))
        lines.append(" ".join(map(str, ("output", *run.output))))
    first = result.first_divergence
    lines.append(f"first {first if first is not None else '-'}")
    return ("\n".join(lines) + "\n").encode("ascii")


def check(
    values: list[int] | tuple[int, ...],
    *,
    storage: Storage,
    factor: int | None = None,
    n: int | None = None,
) -> Comparison:
    """Return the reference only on exact agreement. Invalid inputs never launch C."""
    if type(values) not in (list, tuple) or len(values) > MAX_LENGTH:
        raise ValueError(f"Expected a list or tuple of at most {MAX_LENGTH} readings.")
    values = tuple(values)
    result = compare(values, storage=storage, factor=factor, n=n)
    arguments = ["A" if storage is Storage.SEPARATE else "B", str(len(values))]
    if factor is not None:
        arguments.append(str(factor))
    arguments.extend(map(str, values))
    if _execute(arguments) != _transcript(result):
        raise NativeError("The C output did not match the Python trace.")
    return result
