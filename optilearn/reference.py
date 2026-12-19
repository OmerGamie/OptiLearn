"""Pure Python simulation of the two bounded sensor loops."""

from dataclasses import dataclass
from enum import Enum
from typing import Literal

MAX_LENGTH = 8
MAX_VALUE = 99


class Storage(Enum):
    SEPARATE = "separate"
    SHARED = "shared"


@dataclass(frozen=True, slots=True)
class Step:
    index: int
    before: tuple[int, ...]
    source: Literal["*factor", "cached"]
    addend: int
    after: tuple[int, ...]

    @property
    def out_read(self) -> int:
        return self.before[self.index]

    @property
    def out_write(self) -> int:
        return self.after[self.index]


@dataclass(frozen=True, slots=True)
class Run:
    cached: int | None
    steps: tuple[Step, ...]
    output: tuple[int, ...]


@dataclass(frozen=True, slots=True)
class Comparison:
    original: Run
    candidate: Run
    first_divergence: int | None


def _run(initial: tuple[int, ...], factor: int | None, *, cache: bool) -> Run:
    n = len(initial)
    # Each run owns its storage. Keep a valid backing cell even for n == 0.
    out = list(initial) or [0]
    factor_cell = out if factor is None else [factor]
    cached = factor_cell[0] if cache and n else None
    source: Literal["*factor", "cached"] = "*factor" if cached is None else "cached"
    steps = []
    for i in range(n):
        before = tuple(out)
        addend = factor_cell[0] if cached is None else cached
        out[i] = out[i] + addend
        steps.append(Step(i, before, source, addend, tuple(out)))
    return Run(cached, tuple(steps), tuple(out[:n]))


def _check_value(value: object) -> None:
    if type(value) is not int or not 0 <= value <= MAX_VALUE:
        raise ValueError(f"Each input value must be an integer from 0 to {MAX_VALUE}.")


def compare(
    values: list[int] | tuple[int, ...],
    *,
    storage: Storage,
    factor: int | None = None,
    n: int | None = None,
) -> Comparison:
    """Supply a factor for separate storage. Omit it for shared storage."""
    if not isinstance(values, (list, tuple)) or len(values) > MAX_LENGTH:
        raise ValueError(f"Expected a list or tuple of at most {MAX_LENGTH} readings.")
    if n is not None and (type(n) is not int or n != len(values)):
        raise ValueError("The length must be an integer matching the number of readings.")
    initial = tuple(values)
    for value in initial:
        _check_value(value)
    if storage is Storage.SEPARATE:
        _check_value(factor)
    elif storage is Storage.SHARED:
        if factor is not None:
            raise ValueError("Shared storage takes its factor from out[0].")
    else:
        raise ValueError("Unknown storage contract.")

    original = _run(initial, factor, cache=False)
    candidate = _run(initial, factor, cache=True)
    pairs = zip(original.output, candidate.output, strict=True)
    first = next((i for i, (a, b) in enumerate(pairs) if a != b), None)
    return Comparison(original, candidate, first)
