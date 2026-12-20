"""Reproduce the synthetic lecturer report or summarise a local synthetic-v1 database."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys

from pydantic import TypeAdapter

from .missions import SENSOR_A, SENSOR_B
from .practice import Answer
from .report import Case, Practice, Response, summarise
from .report_examples import REPORT_EXAMPLES, examples
from .review import _marks
from .study import PROTOCOL, Allocation


def encode(document):
    return json.dumps(document, sort_keys=True, indent=2, allow_nan=False) + "\n"


def document(name, cases):
    return dict(mode="synthetic", protocol=PROTOCOL, schema_version=1, example=name,
                cases=[c.model_dump(mode="json") for c in cases], summary=summarise(cases))


def replay(source):
    data = json.loads(source)
    if (not isinstance(data, dict) or data.get("example") not in REPORT_EXAMPLES or data.get("mode") != "synthetic"
            or data.get("protocol") != PROTOCOL or data.get("schema_version") != 1):
        raise ValueError("Unknown example format")
    cases = TypeAdapter(tuple[Case, ...]).validate_python(data["cases"])
    return document(data["example"], cases)


def _practice(db, participant):
    expected = {SENSOR_A.id: "Safe", SENSOR_B.id: "Unsafe"}
    attempts = {}
    for kind, details in db.execute("""
            SELECT kind, details FROM steps WHERE participant=? AND kind IN ('predict','keep','revise')
            ORDER BY sequence""", (participant,)):
        event = json.loads(details)
        task = event["task_version"]
        if kind == "predict":
            answer = Answer.model_validate(event["answer"])
            attempts[task] = dict(task=task, first=int(answer.prediction == expected[task]),
                                  confidence=answer.confidence, prediction=answer.prediction)
        else:
            attempt = attempts[task]
            prediction = attempt["prediction"]
            confidence = attempt["confidence"]
            if kind == "revise":
                answer = Answer.model_validate(event["answer"])
                prediction, confidence = answer.prediction, answer.confidence
            attempt.update(action=kind, final=int(prediction == expected[task]),
                           final_confidence=confidence, changed=prediction != attempt["prediction"])
    for attempt in attempts.values():
        attempt.pop("prediction")
        yield Practice(**attempt)


def _responses(db, participant):
    for row in db.execute("""
            SELECT code, task, decision_point, has_reason, explanation IS NOT NULL AS available,
                   json_extract(details,'$.phase') AS stage
            FROM responses JOIN steps ON code=event_id WHERE participant=? ORDER BY sequence""", (participant,)):
        reason = "available" if row["available"] else "unavailable" if row["has_reason"] else "missing"
        yield Response(stage=row["stage"], task=row["task"], decision_point=row["decision_point"],
                       reason=reason, marks=_marks(db, row["code"]))


def study_summary(path):
    """Read a single snapshot. No session IDs, prose or individual records in the output."""
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        if db.execute("PRAGMA user_version").fetchone()[0] != 1:
            raise ValueError("Unsupported database")
        cases = []
        for pid, protocol, phase, allocation in db.execute("""
                SELECT participant, json_extract(state,'$.protocol'), json_extract(state,'$.phase'),
                       json_extract(state,'$.allocation') FROM runs ORDER BY slot"""):
            if protocol != PROTOCOL:
                raise ValueError("Unsupported protocol")
            a = Allocation.model_validate_json(allocation)
            cases.append(Case(condition=a.condition, immediate=a.immediate, phase=phase,
                              practice=tuple(_practice(db, pid)), responses=tuple(_responses(db, pid))))
        return dict(mode="synthetic", protocol=PROTOCOL, schema_version=1, source="local-study",
                    summary=summarise(cases))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--example", choices=REPORT_EXAMPLES, default="mixed")
    source.add_argument("--replay", action="store_true", help="Recompute a synthetic download from stdin")
    source.add_argument("--study", type=Path, help="Read a synthetic study file locally, aggregates only")
    args = parser.parse_args()
    try:
        if args.study:
            result = study_summary(args.study)
        elif args.replay:
            result = replay(sys.stdin.buffer.read())
        else:
            result = document(args.example, examples(args.example))
        print(encode(result), end="")
    except (ValueError, KeyError, TypeError, sqlite3.Error, OSError):
        parser.error("Invalid synthetic input. Check the source, schema and marks.")


if __name__ == "__main__":
    main()
