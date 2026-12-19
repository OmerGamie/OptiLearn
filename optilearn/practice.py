"""Practice commands and the legal transitions for a pair of sensor missions."""

from typing import Annotated, Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from . import tutor
from .missions import SENSOR_A, SENSOR_B


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Answer(Model):
    prediction: Literal["Safe", "Unsafe", "Unsure"]
    speed: Literal["Faster", "Similar", "Slower", "Uncertain"]
    confidence: Annotated[int, Field(strict=True, ge=1, le=5)]


class Command(Model):
    attempt: UUID


class Submit(Command):
    export_revision: Annotated[int, Field(strict=True, ge=1)] | None = None
    action: Literal["predict", "revise"]
    submission: UUID
    answer: Answer
    reason: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class Proceed(Command):
    action: Literal["keep", "finish", "next", "reset"]


class Reflect(Command):
    action: Literal["reflect"]
    rule: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=240)]


Action = Annotated[Submit | Proceed | Reflect, Field(discriminator="action")]


class Conflict(Exception):
    """Stale attempt, conflicting retry or out-of-order action."""


class SavedAnswer(Model):
    submission: UUID
    answer: Answer


class Attempt(Model):
    id: UUID
    first: SavedAnswer | None = None
    question_id: str | None = None
    model_info: tutor.ModelInfo | None = None
    revision: SavedAnswer | Literal["keep"] | None = None
    finished: bool = False
    reflected: bool = False

    @property
    def stage(self) -> str:
        if not self.first:
            return "predict"
        if not self.revision:
            return "review"
        return "debrief" if self.finished else "trace"

    @property
    def final(self) -> Answer | None:
        if isinstance(self.revision, SavedAnswer):
            return self.revision.answer
        if self.revision == "keep":
            return self.first.answer
        return None

    def advance(self, command: Action) -> "Attempt":
        if command.attempt != self.id:
            raise Conflict
        if command.action == "finish":
            if not self.revision:
                raise Conflict
            return self.model_copy(update={"finished": True})

        if isinstance(command, Submit):
            # The submitted reason never becomes part of a saved answer.
            value = SavedAnswer(submission=command.submission, answer=command.answer)
            if command.action == "predict":
                if self.first and self.first != value:
                    raise Conflict
                return self.model_copy(update={"first": value})
        elif command.action == "keep":
            value = "keep"
        else:
            raise Conflict
        if not self.first or (self.revision and self.revision != value):
            raise Conflict
        return self.model_copy(update={"revision": value})


class Pair(Model):
    a: Attempt
    b: Attempt | None = None

    @property
    def current(self) -> Attempt:
        return self.b or self.a

    def advance(self, command: Action, *, selector: tutor.Selector = tutor.rules) -> "Pair":
        if command.action == "next":
            if command.attempt != self.a.id or not self.a.finished:
                raise Conflict
            return self if self.b else Pair(a=self.a, b=Attempt(id=uuid4()))

        if command.attempt != self.current.id:
            raise Conflict
        if command.action == "reset":
            if not (self.b or self.a.first):
                raise Conflict
            return Pair(a=Attempt(id=uuid4()))
        if isinstance(command, Reflect):
            if not self.b or not self.b.finished:
                raise Conflict
            # The rule itself never crosses the persistence boundary.
            return Pair(a=self.a, b=self.b.model_copy(update={"reflected": True}))

        updated = self.current.advance(command)
        if command.action == "predict" and self.current.first is None:
            # Select once, after validating the transition. Retries and revisions
            # keep the first question even if the transient reason changes.
            selection = tutor.select(
                mode="practice", task_id=SENSOR_B.id if self.b else SENSOR_A.id,
                stage=updated.stage, reason=command.reason, selector=selector,
            )
            updated = updated.model_copy(update={
                "question_id": selection.question.id, "model_info": selection.model,
            })
        return Pair(a=self.a, b=updated) if self.b else Pair(a=updated)
