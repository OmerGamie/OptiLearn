"""Offline, synthetic-only blinded marking. No route serves these packets."""

import argparse
import json
import sys
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, ValidationError

from .assessment import ITEMS
from .practice import Model
from .rubric import score
from .study_store import StudyStore

Mark = Annotated[int, Field(strict=True, ge=0, le=1)]
Reviewer = Literal["one", "two", "consensus"]
CRITERIA = {
    "dependency": "Locate the repeated load and the relevant store and order, or exclude a write to that cell.",
    "justification": "Give an all-input argument for equivalence or demonstrate a permitted difference.",
}


class Rating(Model):
    code: UUID
    dependency: Mark
    justification: Mark


class Batch(Model):
    mode: Literal["synthetic"]
    reviewer: Reviewer
    ratings: list[Rating]


_ELIGIBLE = """
    SELECT r.* FROM responses r JOIN steps s ON s.event_id=r.code
    JOIN runs p ON p.participant=s.participant
    WHERE r.explanation IS NOT NULL AND json_extract(p.state,'$.review')=1
      AND json_extract(p.state,'$.phase') IN ('complete','missed')
"""


def packet(store: StudyStore, reviewer: Literal["one", "two"]) -> dict:
    """Random response codes break chronological and per-participant grouping."""
    if reviewer not in ("one", "two"):
        raise ValueError("Unknown reviewer")
    with store.transaction() as db:
        records = [
            dict(code=row["code"], item=ITEMS[row["task"]].model_dump(mode="json"),
                 explanation=row["explanation"])
            for row in db.execute(_ELIGIBLE + " ORDER BY r.code")
        ]
    return dict(mode="synthetic", reviewer=reviewer, rubric_version=1, criteria=CRITERIA, records=records)


def submit(store: StudyStore, batch: Batch):
    """Insert once, with all-or-nothing validation even for a mixed batch."""
    with store.transaction() as db:
        for rating in batch.ratings:
            code = str(rating.code)
            if not db.execute(_ELIGIBLE + " AND r.code=?", (code,)).fetchone():
                raise ValueError("Unavailable response")
            marks = _marks(db, code)
            values = (rating.dependency, rating.justification)
            if batch.reviewer in marks:
                if marks[batch.reviewer] != values:
                    raise ValueError("Original rating is immutable")
                continue
            if batch.reviewer == "consensus":
                if not {"one", "two"} <= marks.keys():
                    raise ValueError("Two independent ratings required")
                for a, b, agreed in zip(marks["one"], marks["two"], values, strict=True):
                    if a == b and agreed != a:
                        raise ValueError("Already agreed")
            db.execute("INSERT INTO ratings VALUES(?,?,?,?)", (code, batch.reviewer, *values))


def _marks(db, code):
    return {r["reviewer"]: (r["dependency"], r["justification"])
            for r in db.execute("SELECT * FROM ratings WHERE code=?", (code,))}


def reviewed_score(db, code: str):
    """Only matching or reconciled criteria become final. Never infer prose quality."""
    row = db.execute("SELECT * FROM responses WHERE code=?", (code,)).fetchone()
    if not row:
        raise ValueError("Unknown response")
    final = final_marks(_marks(db, code))
    return score(row["task"], row["decision"], has_reason=bool(row["has_reason"]),
                 dependency=final[0], justification=final[1])


def final_marks(marks):
    final = marks.get("consensus", (None, None))
    if "consensus" not in marks and {"one", "two"} <= marks.keys():
        final = tuple(a if a == b else None for a, b in zip(marks["one"], marks["two"], strict=True))
    return final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["export", "import"])
    parser.add_argument("reviewer", choices=["one", "two", "consensus"])
    args = parser.parse_args()
    store = StudyStore()
    store.initialise()
    try:
        if args.action == "export":
            print(json.dumps(packet(store, args.reviewer), indent=2))
        else:
            batch = Batch.model_validate_json(sys.stdin.buffer.read())
            if batch.reviewer != args.reviewer:
                raise ValueError("Reviewer mismatch")
            submit(store, batch)
    except (ValidationError, ValueError):
        parser.error("Invalid synthetic review request. Check the reviewer, response codes and binary marks.")


if __name__ == "__main__":
    main()
