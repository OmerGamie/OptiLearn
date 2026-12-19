"""Persistence across restarts and competing writes from separate connections."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

from optilearn.practice import Answer, Conflict, Proceed, Submit
from optilearn.store import PracticeStore


def test_competing_submissions_and_restart(tmp_path):
    path = tmp_path / "practice.sqlite3"
    store = PracticeStore(path)
    store.initialise()
    session = uuid4().hex
    attempt = store.load(session).current
    barrier = Barrier(2)

    def submit(choice):
        command = Submit(
            action="predict",
            attempt=attempt.id,
            submission=uuid4(),
            answer=Answer(prediction=choice, speed="Similar", confidence=1),
            reason="Synthetic explanation",
        )
        barrier.wait(timeout=5)
        try:
            return store.load(session, command).current
        except Conflict:
            return None

    with ThreadPoolExecutor(max_workers=2) as pool:
        saved = [state for state in pool.map(submit, ("Safe", "Unsafe")) if state]
    assert len(saved) == 1
    assert saved[0].stage == "review"

    reopened = PracticeStore(path)
    reopened.initialise()
    assert reopened.load(session).current == saved[0]
    keep = Proceed(action="keep", attempt=attempt.id)
    result = reopened.load(session, keep).current
    assert result.final == saved[0].first.answer
    assert reopened.load(session, keep).current == result
    assert b"Synthetic explanation" not in path.read_bytes()


def test_upgrade_saved_a_and_reopen_pair(tmp_path):
    import sqlite3
    from contextlib import closing

    from optilearn.missions import SENSOR_A
    from optilearn.practice import Attempt, SavedAnswer

    store = PracticeStore(tmp_path / "practice.sqlite3")
    store.initialise()
    session = uuid4().hex
    first = SavedAnswer(submission=uuid4(), answer=Answer(prediction="Safe", speed="Similar", confidence=4))
    a = Attempt(id=uuid4(), first=first, revision="keep", finished=True)
    # P1.2 saved one row and had no reflection field.
    with closing(sqlite3.connect(store.path)) as db, db:
        db.execute("INSERT INTO practice(session, mission, state) VALUES(?, ?, ?)",
                   (session, SENSOR_A.id, a.model_dump_json(exclude={"reflected"})))
    assert store.load(session).current == a
    next_mission = Proceed(attempt=a.id, action="next")
    pair = store.load(session, next_mission)
    assert pair.a == a and pair.b.stage == "predict"
    saved = store.load(session, Submit(action="predict", attempt=pair.b.id, submission=uuid4(),
                                       answer=first.answer, reason="Transient B"))
    reopened = PracticeStore(store.path)
    reopened.initialise()
    assert reopened.load(session) == saved
    replay = reopened.load(session, Proceed(attempt=saved.b.id, action="reset"))
    assert replay.b is None and replay.a.id != a.id and replay.a.first is None
    assert store.load(session) == replay
