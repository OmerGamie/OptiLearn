"""Lecturer-only key and arithmetic. No inference from explanations."""

from dataclasses import dataclass
from typing import Literal

KEY = {
    "points-37-v1": "Safe",
    "points-62-v1": "Unsafe",
    "samples-18-v1": "Unsafe",
    "samples-54-v1": "Safe",
    "prices-v1": "Safe",
    "frames-v1": "Unsafe",
    "bins-v1": "Unsafe",
    "levels-v1": "Safe",
}


@dataclass(frozen=True, slots=True)
class Score:
    decision: int | None
    has_reason: bool
    dependency: int | None
    justification: int | None

    @property
    def pending(self) -> bool:
        return self.has_reason and (self.dependency is None or self.justification is None)

    @property
    def total(self) -> int | None:
        if self.decision is None or self.dependency is None or self.justification is None:
            return None
        return self.decision + self.dependency + self.justification


def score(
    item_id: str,
    decision: Literal["Safe", "Unsafe", "Unsure"] | None = None,
    *,
    has_reason: bool = False,
    dependency: int | None = None,
    justification: int | None = None,
) -> Score:
    """Score the choice and carry through only explicitly supplied human marks."""
    expected = KEY[item_id]
    if decision not in (None, "Safe", "Unsafe", "Unsure"):
        raise ValueError("Unknown decision")
    if type(has_reason) is not bool:
        raise ValueError("Indicate whether a reason was supplied")
    for mark in (dependency, justification):
        if mark is not None and (not has_reason or type(mark) is not int or mark not in (0, 1)):
            raise ValueError("Only supplied reasoning can receive a human mark of 0 or 1")
    point = None if decision is None else int(decision == expected)
    return Score(point, has_reason, dependency, justification)
