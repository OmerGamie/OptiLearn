"""Versioned practice history. Replay needs neither learner prose nor a live selector."""

import csv
from datetime import datetime, timedelta, UTC
from io import StringIO
import json
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, Field, model_validator

from . import tutor
from .missions import SENSOR_A, SENSOR_B
from .practice import Attempt, Model, Pair, SavedAnswer

Kind = Literal["start", "predict", "keep", "revise", "finish", "reflect"]
Mode = Literal["practice", "synthetic"]
SelectorVersion = Literal["general-v1", "rules-v1", "tfidf-softmax-v1", "unknown"]
Evidence = Literal["examples-v1", "debrief-v1", "pair-v1"]


class Event(Model):
    schema_version: Literal[1]
    mode: Mode
    session_id: UUID
    sequence: int = Field(strict=True, ge=1)
    event_id: UUID
    recorded_at: AwareDatetime
    origin: Literal["live", "migration", "fixture"]
    task_version: Literal["sensor-a-v1", "sensor-b-v1"]
    attempt_id: UUID
    kind: Kind
    # No allocation or assessment in this schema.
    condition: None = None
    form: None = None
    assessment_stage: None = None
    response: SavedAnswer | None = None
    selector: SelectorVersion | None = None
    bank: Literal["questions-v1"] | None = None
    question_id: str | None = Field(default=None, pattern=r"^[a-z]+-v[0-9]+$")
    model: tutor.ModelInfo | None = None
    evidence_id: Evidence | None = None
    engine: Literal["python", "native-checked"] | None = None
    capture: Literal["p22-captured-a"] | None = None
    reason: str | None = Field(default=None, min_length=1, max_length=500)
    purpose: Literal["personal-export-v1"] | None = None

    @model_validator(mode="after")
    def check_fields(self):
        if (self.origin == "fixture") != (self.mode == "synthetic"):
            raise ValueError("Mixed record sources")
        if (self.kind in ("predict", "revise")) != (self.response is not None):
            raise ValueError("Expected a response only for a prediction or revision")
        if self.kind == "predict":
            if not self.selector or (self.origin != "migration" and not (self.question_id and self.bank)):
                raise ValueError("Missing selection provenance")
            if (self.selector == tutor.MODEL_VERSION) != (self.model is not None):
                raise ValueError("Inconsistent model metadata")
        elif any((self.selector, self.bank, self.question_id, self.model)):
            raise ValueError("Unexpected prompt")
        if (self.reason is None) != (self.purpose is None) or (
            self.reason and (not self.response or self.origin != "live")
        ):
            raise ValueError("Unexpected text")
        if self.engine and not self.evidence_id:
            raise ValueError("Unexpected engine")
        if self.capture and (self.engine != "native-checked" or self.evidence_id != "debrief-v1"):
            raise ValueError("Unexpected timing evidence")
        if self.evidence_id:
            expected = "examples-v1" if self.kind in ("keep", "revise") else (
                "debrief-v1" if self.task_version == SENSOR_A.id else "pair-v1"
            )
            if self.kind not in ("keep", "revise", "finish") or self.evidence_id != expected:
                raise ValueError("Unexpected execution evidence")
        return self


def next_time(previous: datetime | None) -> datetime:
    now = datetime.now(UTC)
    return max(now, previous + timedelta(microseconds=1)) if previous else now


def transitions(attempt: Attempt):
    """Expand the known state of an older row, in causal order."""
    yield "start"
    if attempt.first:
        yield "predict"
    if attempt.revision:
        yield "keep" if attempt.revision == "keep" else "revise"
    if attempt.finished:
        yield "finish"
    if attempt.reflected:
        yield "reflect"


def reconstruct(events: list[Event]) -> Pair:
    """Reject gaps, repetitions, impossible transitions and cross-session splices."""
    attempts = {}
    ids = set()
    previous = None
    for index, event in enumerate(events, 1):
        if (event.sequence != index or event.event_id in ids
                or event.session_id != events[0].session_id or event.mode != events[0].mode
                or (previous and event.recorded_at <= previous)):
            raise ValueError("Invalid event stream")
        ids.add(event.event_id)
        previous = event.recorded_at
        task = event.task_version
        if task == SENSOR_B.id:
            if not attempts.get(SENSOR_A.id) or not attempts[SENSOR_A.id].finished:
                raise ValueError("Premature second mission")
        elif SENSOR_B.id in attempts:
            raise ValueError("Closed mission")
        current = attempts.get(task)
        if event.kind == "start":
            if current or any(a.id == event.attempt_id for a in attempts.values()):
                raise ValueError("Duplicate attempt")
            attempts[task] = Attempt(id=event.attempt_id)
            continue
        if not current or current.id != event.attempt_id:
            raise ValueError("Unknown attempt")
        if event.kind == "predict" and current.stage == "predict":
            changes = dict(first=event.response, question_id=event.question_id, model_info=event.model)
        elif event.kind in ("keep", "revise") and current.stage == "review":
            changes = dict(revision=event.response or "keep")
        elif event.kind == "finish" and current.stage == "trace":
            changes = dict(finished=True)
        elif (event.kind == "reflect" and task == SENSOR_B.id
              and current.finished and not current.reflected):
            changes = dict(reflected=True)
        else:
            raise ValueError("Out-of-order event")
        attempts[task] = current.model_copy(update=changes)
    if not attempts:
        raise ValueError("Missing session")
    return Pair(a=attempts[SENSOR_A.id], b=attempts.get(SENSOR_B.id))


def json_export(events: list[Event]) -> bytes:
    reconstruct(events)
    return (json.dumps([e.model_dump(mode="json") for e in events], indent=2) + "\n").encode()


def csv_export(events: list[Event]) -> bytes:
    reconstruct(events)
    stream = StringIO(newline="")
    fields = [k for k in Event.model_fields if k not in ("response", "model", "reason")]
    fields += ["submission", "prediction", "speed", "confidence", "model_version",
               "model_confidence", "fallback_reason", "reason_json"]
    writer = csv.DictWriter(stream, fieldnames=fields, quoting=csv.QUOTE_ALL)
    writer.writeheader()
    for event in events:
        row = event.model_dump(mode="json", exclude={"response", "model", "reason"})
        if event.response:
            row.update(submission=str(event.response.submission), **event.response.answer.model_dump())
        if event.model:
            row.update(model_version=event.model.version, model_confidence=event.model.confidence,
                       fallback_reason=event.model.fallback_reason)
        if event.reason:
            # Always start with letters, even for invisible prefixes and formula-like text.
            row["reason_json"] = "text:" + json.dumps(event.reason, ensure_ascii=True)
        writer.writerow(row)
    return stream.getvalue().encode()
