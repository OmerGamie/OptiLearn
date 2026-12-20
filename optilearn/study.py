"""Protocol for a local synthetic rehearsal. No browser-selected assignment or tasks."""

from itertools import product
from random import Random
from typing import Annotated, Literal
from uuid import UUID, uuid4

from pydantic import Field, StrictBool, StringConstraints

from .assessment import FORMS
from .practice import Attempt, Conflict, Model, Pair

PROTOCOL = "synthetic-v1"
SEED = 20261220
DELAY = 21
Condition = Literal["targeted", "general"]
Phase = Literal["baseline", "practice", "immediate", "waiting", "delayed", "retention", "complete", "missed"]
ASSESSMENTS = ("baseline", "immediate", "delayed", "retention")


class Allocation(Model):
    slot: int
    condition: Condition
    immediate: Literal["transfer-x", "transfer-y"]
    reverse: bool
    tasks: tuple[str, ...]


def allocate(slot: int) -> Allocation:
    """One-based slots. Each full block crosses condition, form and order."""
    if slot < 1:
        raise ValueError("Invalid allocation slot")
    block, offset = divmod(slot - 1, 8)
    rng = Random(SEED + block)
    pairs = list(product((False, True), repeat=2))
    rng.shuffle(pairs)
    schedule = []
    for y_first, reverse in pairs:
        dyad = [("targeted", y_first, reverse), ("general", not y_first, not reverse)]
        rng.shuffle(dyad)
        schedule.extend(dyad)
    condition, y_first, reverse = schedule[offset]
    first, second = ("transfer-y", "transfer-x") if y_first else ("transfer-x", "transfer-y")
    tasks = []
    for form, flip in (("baseline", reverse), (first, reverse), (second, not reverse), ("retention", not reverse)):
        tasks.extend(sorted(FORMS[form], reverse=flip))
    return Allocation(slot=slot, condition=condition, immediate=first, reverse=reverse, tasks=tuple(tasks))


class Start(Model):
    confirm: Literal["synthetic-only"]
    review: StrictBool


class Assessment(Model):
    step: UUID
    decision: Literal["Safe", "Unsafe", "Unsure"] | None
    reason: Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]


class Control(Model):
    step: UUID
    action: Literal["immediate", "day20", "day21", "follow", "miss", "withdraw", "revoke"]


class Run(Model):
    protocol: Literal["synthetic-v1"] = PROTOCOL
    id: UUID = Field(default_factory=uuid4)
    step: UUID = Field(default_factory=uuid4)
    allocation: Allocation
    review: StrictBool
    phase: Phase = "baseline"
    index: Literal[0, 1] = 0
    day: int = 0
    pair: Pair | None = None

    @property
    def active(self):
        return self.phase not in ("complete", "missed")

    @property
    def form(self):
        if self.phase in ("baseline", "retention"):
            return self.phase
        if self.phase == "immediate":
            return self.allocation.immediate
        if self.phase == "delayed":
            return "transfer-y" if self.allocation.immediate == "transfer-x" else "transfer-x"
        return None

    @property
    def item(self):
        if self.phase in ASSESSMENTS:
            return self.allocation.tasks[2 * ASSESSMENTS.index(self.phase) + self.index]
        return None

    def move(self, **updates):
        return self.model_copy(update={"step": uuid4(), **updates})

    def answered(self, step: UUID):
        if step != self.step or not self.item:
            raise Conflict
        if self.index == 0:
            return self.move(index=1)
        if self.phase == "baseline":
            return self.move(phase="practice", index=0, pair=Pair(a=Attempt(id=uuid4())))
        return self.move(index=0, phase={
            "immediate": "waiting", "delayed": "retention", "retention": "complete"
        }[self.phase])

    def control(self, change: Control):
        if change.step != self.step:
            raise Conflict
        if change.action == "revoke" and self.review:
            return self.move(review=False)
        if (change.action == "immediate" and self.phase == "practice"
                and self.pair.b and self.pair.b.reflected):
            return self.move(phase="immediate", pair=None)
        if self.phase == "waiting":
            if change.action == "day20" and self.day == 0:
                return self.move(day=20)
            if change.action == "day21" and self.day < DELAY:
                return self.move(day=DELAY)
            if self.day == DELAY and change.action in ("follow", "miss"):
                return self.move(phase="delayed" if change.action == "follow" else "missed")
        raise Conflict
