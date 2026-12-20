"""Generate a fixed synthetic event pair without opening the practice database."""

from datetime import datetime, timedelta, UTC
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import UUID

from .events import Event, csv_export, json_export
from .missions import SENSOR_A, SENSOR_B
from .practice import Answer, SavedAnswer
from .tutor import BANK_VERSION


def synthetic_pair() -> list[Event]:
    start = datetime(2000, 1, 1, tzinfo=UTC)
    rows = []
    for index, mission in enumerate((SENSOR_A, SENSOR_B)):
        decision = "revise" if index == 0 else "keep"
        stages = ["start", "predict", decision, "finish"]
        if index == 1:
            stages.append("reflect")
        for kind in stages:
            sequence = len(rows) + 1
            fields = {}
            if kind in ("predict", "revise"):
                answer = Answer(prediction="Safe" if kind == "revise" else "Unsafe",
                                confidence=4 if kind == "revise" else 2, speed="Uncertain")
                fields.update(response=SavedAnswer(submission=UUID(int=200+sequence), answer=answer))
            if kind == "predict":
                fields.update(selector="general-v1", bank=BANK_VERSION, question_id="revisit-v1")
            rows.append(Event(
                schema_version=1, mode="synthetic", origin="fixture", session_id=UUID(int=1),
                sequence=sequence, recorded_at=start + timedelta(seconds=sequence),
                task_version=mission.id, attempt_id=UUID(int=2+index), event_id=UUID(int=100+sequence),
                kind=kind, **fields,
            ))
    return rows


def write_fixtures():
    directory = Path(__file__).resolve().parents[1] / "build" / "synthetic"
    directory.mkdir(parents=True, exist_ok=True)
    events = synthetic_pair()
    for suffix, data in (("json", json_export(events)), ("csv", csv_export(events))):
        with NamedTemporaryFile(dir=directory, delete=False) as stream:
            stream.write(data)
        Path(stream.name).replace(directory / f"pair-v1.{suffix}")


if __name__ == "__main__":
    write_fixtures()
