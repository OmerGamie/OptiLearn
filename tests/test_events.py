"""Synthetic-only migration, replay, ordering, consent, erasure and export checks."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import csv
from datetime import datetime, UTC
from io import StringIO
import json
import sqlite3
from uuid import uuid4

from pydantic import TypeAdapter, ValidationError
import pytest

from optilearn import events, local_tutor, tutor
from optilearn.events import Event, csv_export, json_export, reconstruct
from optilearn.fixtures import synthetic_pair
from optilearn.missions import SENSOR_A, SENSOR_B
from optilearn.practice import Answer, Attempt, Conflict, Pair, Proceed, Reflect, SavedAnswer, Submit
from optilearn.store import PracticeStore

STREAM = TypeAdapter(list[Event])


@pytest.fixture
def store(tmp_path):
    db = PracticeStore(tmp_path / "lab.sqlite3")
    db.initialise()
    return db


def prediction(attempt, reason="synthetic", revision=None, action="predict"):
    return Submit(action=action, attempt=attempt, submission=uuid4(), export_revision=revision,
                  answer=Answer(prediction="Safe" if action == "revise" else "Unsafe",
                                speed="Similar", confidence=3), reason=reason)


def test_reconstruct_export_after_concurrent_retries_and_restart(store):
    session = uuid4().hex
    a = store.load(session).a.id
    first = prediction(a, "One test passed.")
    with ThreadPoolExecutor(4) as pool:
        attempts = list(pool.map(lambda _: store.load(session, first), range(4)))
    assert attempts.count(attempts[0]) == 4
    store.selector = tutor.general
    store.load(session, first.model_copy(update={"reason": "changed"}))
    revision = prediction(a, action="revise")
    for command in [revision, Proceed(attempt=a, action="finish"), Proceed(attempt=a, action="next")]:
        assert store.load(session, command) == store.load(session, command)
    b = store.load(session).b.id
    for command in [prediction(b), Proceed(attempt=b, action="keep"), Proceed(attempt=b, action="finish"),
                    Reflect(attempt=b, action="reflect", rule="private-rule-marker")]:
        assert store.load(session, command) == store.load(session, command)
    reopened = PracticeStore(store.path)
    reopened.initialise()
    data = json_export(reopened.export(session, b))
    assert session.encode() not in data and b"private-rule-marker" not in data
    rows = STREAM.validate_json(data)
    assert [e.kind for e in rows] == ["start", "predict", "revise", "finish",
                                      "start", "predict", "keep", "finish", "reflect"]
    assert rows[1].selector == "rules-v1" and rows[1].question_id == "input-v1"
    assert rows[5].selector == "general-v1" and rows[5].question_id == "revisit-v1"
    assert reconstruct(rows) == reopened.load(session)
    assert rows[1].response.answer == first.answer and rows[2].response.answer == revision.answer
    assert all(e.reason is e.purpose is e.condition is e.form is e.assessment_stage is None for e in rows)
    assert data == json_export(reopened.export(session, b))


def test_synthetic_pair_is_deterministic_and_distinct():
    rows = synthetic_pair()
    assert all(e.mode == "synthetic" and e.origin == "fixture" for e in rows)
    assert json_export(rows) == json_export(synthetic_pair())
    assert csv_export(rows) == csv_export(synthetic_pair())
    assert reconstruct(STREAM.validate_json(json_export(rows))).b.reflected
    with pytest.raises(ValidationError):
        Event.model_validate(rows[0].model_dump() | {"mode": "practice"})


@pytest.mark.parametrize("field", ["schema_version", "sequence", "event_id", "session_id", "recorded_at",
                                   "attempt_id", "task_version", "kind", "response", "selector", "question_id"])
def test_missing_fields_rejected(field):
    data = synthetic_pair()[1].model_dump()
    del data[field]
    with pytest.raises(ValidationError):
        Event.model_validate(data)


def test_stream_rejects_mixed_ids_duplicates_gaps_and_invalid_steps():
    rows = synthetic_pair()
    for change in (dict(session_id=uuid4()), dict(sequence=4), dict(recorded_at=rows[0].recorded_at),
                   dict(event_id=rows[0].event_id), dict(attempt_id=uuid4())):
        with pytest.raises(ValueError):
            reconstruct([rows[0], rows[1].model_copy(update=change)])
    with pytest.raises(ValueError):
        reconstruct([rows[0], rows[3].model_copy(update={"sequence": 2})])
    with pytest.raises(ValueError):
        reconstruct([])


def test_order_when_clock_moves_back():
    future = datetime(2100, 1, 1, tzinfo=UTC)
    assert events.next_time(future) > future


@pytest.mark.parametrize("prefix", ["=", "+", "-", "@", " \t=", "\r\n-", "\ufeff@", "＝", '\x00="'])
def test_formula_text_is_data_and_erased_on_withdrawal(store, prefix):
    session = uuid4().hex
    attempt = store.load(session).a.id
    reason = prefix + 'private-marker,"text"\r\n=another'
    consent = store.permission(session, attempt, 0, True)
    assert store.permission(session, attempt, 0, True) == consent
    command = prediction(attempt, reason, consent.revision)
    store.load(session, command)
    rows = store.export(session, attempt)
    assert STREAM.validate_json(json_export(rows))[1].reason == command.reason
    parsed = list(csv.DictReader(StringIO(csv_export(rows).decode())))
    assert len(parsed) == 2 and parsed[1]["purpose"] == "personal-export-v1"
    cell = parsed[1]["reason_json"]
    assert cell.startswith("text:") and json.loads(cell[5:]) == command.reason
    assert not any(v.lstrip().startswith(("=", "+", "-", "@")) for row in parsed for v in row.values())
    assert b"private-marker" in store.path.read_bytes()
    store.permission(session, attempt, consent.revision, False)
    with pytest.raises(Conflict):
        store.permission(session, attempt, 0, True)
    store.load(session, command)
    assert all(e.reason is e.purpose is None for e in store.export(session, attempt))
    assert all(b"private-marker" not in p.read_bytes() for p in store.path.parent.glob("lab.sqlite3*"))
    store.permission(session, attempt, 2, True)
    assert store.export(session, attempt)[1].reason is None
    with pytest.raises(Conflict):
        store.load(session, prediction(attempt, reason, 1, "revise"))
    store.load(session, prediction(attempt, reason, action="revise"))
    assert b"private-marker" not in store.path.read_bytes()


def test_pair_withdrawal_deletion_and_unrelated_session(store):
    left, right = uuid4().hex, uuid4().hex
    a = store.load(left).a.id
    other = store.load(right).a.id
    for session, attempt, marker in [(left, a, "erase-marker"), (right, other, "preserve-marker")]:
        store.permission(session, attempt, 0, True)
        store.load(session, prediction(attempt, marker * 31, 1))
    for action in ("keep", "finish", "next"):
        pair = store.load(left, Proceed(attempt=a, action=action))
    b = pair.b.id
    store.load(left, prediction(b, "erase-marker-b" * 30, 1))
    store.load(left, prediction(b, "erase-marker-revised" * 24, 1, "revise"))
    saved = store.export(right, other)
    for operation in (store.delete, store.export, lambda s, i: store.permission(s, i, 1, False)):
        with pytest.raises(Conflict):
            operation(right, b)
    store.permission(left, b, 1, False)
    assert b"erase-marker" not in store.path.read_bytes()
    assert store.export(right, other) == saved
    assert reconstruct(store.export(left, b)) == store.load(left)
    store.delete(right, other)
    assert b"preserve-marker" not in store.path.read_bytes()
    with closing(sqlite3.connect(store.path)) as db:
        for table in ("events", "history", "practice"):
            assert db.execute(f"SELECT DISTINCT session FROM {table}").fetchall() == [(left,)]
    with pytest.raises(Conflict):
        store.export(right, other)
    assert store.load(right).a.id != other


def test_reset_rolls_back_as_one_and_restarts_private(store):
    session = uuid4().hex
    attempt = store.load(session).a.id
    store.permission(session, attempt, 0, True)
    before = store.load(session, prediction(attempt, "reset-marker", 1))
    rows = store.export(session, attempt)
    reset = Proceed(action="reset", attempt=attempt)
    with closing(sqlite3.connect(store.path)) as db, db:
        db.execute("CREATE TRIGGER fail BEFORE INSERT ON events BEGIN SELECT RAISE(ABORT,'test'); END")
    with pytest.raises(sqlite3.IntegrityError):
        store.load(session, reset)
    assert store.load(session) == before and store.export(session, attempt) == rows
    with closing(sqlite3.connect(store.path)) as db, db:
        db.execute("DROP TRIGGER fail")
    pair, privacy = store.step(session, reset)
    assert store.load(session, reset) == pair and not privacy.retain
    new = store.export(session, pair.a.id)
    assert len(new) == 1 and new[0].session_id != rows[0].session_id
    assert b"reset-marker" not in store.path.read_bytes()


def test_upgrade_v1_pair_and_resume_without_invented_provenance(tmp_path):
    path = tmp_path / "old.sqlite3"
    session = uuid4().hex
    answer = SavedAnswer(submission=uuid4(), answer=prediction(uuid4()).answer)
    a = Attempt(id=uuid4(), first=answer, revision="keep", finished=True)
    b = Attempt(id=uuid4(), first=answer, question_id="input-v1")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("PRAGMA user_version=1")
        db.execute("CREATE TABLE practice(session,mission,state,previous, PRIMARY KEY(session,mission))")
        for task, attempt in [(SENSOR_A.id, a), (SENSOR_B.id, b)]:
            db.execute("INSERT INTO practice VALUES(?,?,?,NULL)", (session, task, attempt.model_dump_json()))
    store = PracticeStore(path, selector=local_tutor.LocalSelector(None, None))
    store.initialise()
    rows = store.export(session, b.id)
    assert reconstruct(rows) == Pair(a=a, b=b)
    assert all(e.origin == "migration" for e in rows)
    assert rows[1].selector == rows[-1].selector == "unknown"
    store.initialise()
    assert rows == store.export(session, b.id)
    pair = store.load(session, Proceed(attempt=b.id, action="keep"))
    assert reconstruct(store.export(session, b.id)) == pair


def test_selector_input_absent_after_failure(store, caplog):
    store.selector = local_tutor.LocalSelector(None, None)
    session = uuid4().hex
    attempt = store.load(session).a.id
    store.load(session, prediction(attempt, "private-model-marker"))
    rows = store.export(session, attempt)
    assert rows[1].model.fallback_reason == "model_unavailable"
    assert rows[1].selector == tutor.MODEL_VERSION
    assert "private-model-marker" not in caplog.text
    for data in (store.path.read_bytes(), json_export(rows), csv_export(rows)):
        assert b"private-model-marker" not in data


def test_evidence_is_once_only_and_cannot_revive_deleted_attempts(store):
    session = uuid4().hex
    a = store.load(session).a.id
    store.load(session, prediction(a))
    attempt = store.load(session, Proceed(attempt=a, action="keep")).a
    store.evidence(session, attempt, native=False, capture=False)
    rows = store.export(session, a)
    assert rows[-1].engine == "python" and rows[-1].capture is None
    store.evidence(session, attempt, native=True, capture=False)
    assert store.export(session, a) == rows
    store.delete(session, a)
    store.evidence(session, attempt, native=True, capture=False)
    with pytest.raises(Conflict):
        store.export(session, a)


def test_opt_out_does_not_retain_first_text_on_retry(store):
    session = uuid4().hex
    attempt = store.load(session).a.id
    first = prediction(attempt, "private-retry-marker")
    store.load(session, first)
    consent = store.permission(session, attempt, 0, True)
    store.load(session, first.model_copy(update={"export_revision": consent.revision}))
    assert store.export(session, attempt)[1].reason is None
    assert b"private-retry-marker" not in store.path.read_bytes()
    assert store.path.stat().st_mode & 0o077 == 0


def test_unknown_schema_refused(tmp_path):
    path = tmp_path / "future.sqlite3"
    with closing(sqlite3.connect(path)) as db:
        db.execute("PRAGMA user_version=99")
    with pytest.raises(RuntimeError):
        PracticeStore(path).initialise()
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("PRAGMA user_version").fetchone() == (99,)
