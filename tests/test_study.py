"""Protocol, privacy and blinded scoring using disposable synthetic databases."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from uuid import uuid4

from pydantic import ValidationError
import pytest

from optilearn import local_tutor, train_tutor, tutor
from optilearn.assessment import FORMS, ITEMS
from optilearn.practice import Answer, Conflict, Proceed, Reflect, Submit
from optilearn.review import Batch, Rating, packet, reviewed_score, submit
from optilearn.rubric import KEY
from optilearn.study import Assessment, Control, Start, allocate
from optilearn.study_store import StudyStore


@pytest.fixture
def store(tmp_path):
    study = StudyStore(tmp_path / "synthetic.sqlite3")
    study.initialise()
    return study


def start(store, token="left", review=False):
    return store.start(token, Start(confirm="synthetic-only", review=review))


def change(store, action, token="left"):
    return store.control(token, Control(step=store.get(token).step, action=action))


def respond(store, token="left", reason="invented-marker", choice="Unsure"):
    run = store.get(token)
    return store.respond(token, Assessment(step=run.step, decision=choice, reason=reason))


def practise(store, token="left"):
    assert store.get(token).phase == "practice"
    for action in ("next", "reflect"):
        attempt = store.get(token).pair.current.id
        first = Submit(action="predict", attempt=attempt, submission=uuid4(),
                       answer=Answer(prediction="Unsafe", speed="Similar", confidence=2),
                       reason="The pointer stays the same. practice-marker")
        saved = store.practice(token, first)
        assert store.practice(token, first.model_copy(update={"reason": "A test passed."})) == saved
        with pytest.raises(Conflict):
            store.practice(token, Proceed(action="reset", attempt=attempt))
        with pytest.raises(Conflict):
            change(store, "immediate", token)
        if action == "next":
            store.practice(token, Proceed(action="keep", attempt=attempt))
        else:
            store.practice(token, first.model_copy(update={"action": "revise", "submission": uuid4()}))
        store.practice(token, Proceed(action="finish", attempt=attempt))
        if action == "next":
            store.practice(token, Proceed(action="next", attempt=attempt))
        else:
            store.practice(token, Reflect(action="reflect", attempt=attempt, rule="private-rule-marker"))
    return change(store, "immediate", token)


def waiting(store, token="left", review=False):
    start(store, token, review)
    respond(store, token)
    respond(store, token)
    practise(store, token)
    respond(store, token)
    return respond(store, token)


def finish(store, token="left", review=False):
    waiting(store, token, review)
    change(store, "day21", token)
    change(store, "follow", token)
    for _ in range(4):
        run = respond(store, token)
    assert run.phase == "complete"
    return run


def rows(store, table):
    with store.transaction() as db:
        return db.execute(f"SELECT * FROM {table}").fetchall()


@pytest.mark.parametrize("block", [0, 1, 7, 83])
def test_balanced_schedule(block):
    entries = [allocate(8 * block + i) for i in range(1, 9)]
    assert entries == [allocate(entry.slot) for entry in entries]
    assert Counter((a.condition, a.immediate, a.reverse) for a in entries) == Counter(
        product(("general", "targeted"), ("transfer-x", "transfer-y"), (False, True)))
    for entry in entries:
        assert set(entry.tasks) == set(ITEMS) and len(entry.tasks) == 8
        assert set(entry.tasks[:2]) == FORMS["baseline"]
        assert set(entry.tasks[2:4]) == FORMS[entry.immediate]
        assert set(entry.tasks[-2:]) == FORMS["retention"]
    for arm in ("general", "targeted"):
        for pair in FORMS.values():
            a, b = sorted(pair)
            assert sum(e.tasks.index(a) < e.tasks.index(b) for e in entries if e.condition == arm) == 2


def test_repeated_registration_is_atomic_and_does_not_reassign(store, monkeypatch):
    with ThreadPoolExecutor(6) as pool:
        attempts = list(pool.map(lambda _: start(store), range(6)))
    assert attempts.count(attempts[0]) == 6
    saved = respond(store)
    fresh = StudyStore(store.path)
    fresh.initialise()
    assert start(fresh, review=True) == saved
    assert start(fresh, "right").allocation.slot == 2
    assert len(rows(store, "steps")) == 3
    monkeypatch.setattr("optilearn.study_store.allocate", lambda *_: pytest.fail("Redraw"))
    assert start(fresh) == saved and not saved.review


def test_two_conditions_and_saved_order_across_all_phases(store, caplog):
    store.model = local_tutor.decode(train_tutor.train(train_tutor.split()[0]))
    runs = [finish(store, token) for token in ("left", "right")]
    assert {r.allocation.condition for r in runs} == {"targeted", "general"}
    assert {r.allocation.immediate for r in runs} == {"transfer-x", "transfer-y"}
    for run in runs:
        steps = [r for r in rows(store, "steps") if r["participant"] == str(run.id)]
        assert [r["sequence"] for r in steps] == list(range(1, len(steps)+1))
        assert all(a["stamp"] < b["stamp"] for a, b in zip(steps, steps[1:]))
        answers = [json.loads(r["details"]) for r in steps if r["kind"] == "answer"]
        assert tuple(e["task_version"] for e in answers) == run.allocation.tasks
        assert all(e["simulated_day"] == 21 for e in answers[4:])
        assert all("question_id" not in e and "engine" not in e for e in answers)
        assert [r["kind"] for r in steps if json.loads(r["details"])["phase"] == "practice"] == [
            "predict", "keep", "finish", "next", "predict", "revise", "finish", "reflect", "immediate"]
        for question in [json.loads(r["details"]) for r in steps if r["kind"] == "predict"]:
            if run.allocation.condition == "targeted":
                assert question["question_id"] == "cell-v1" and question["model"]["confidence"] > .5
            else:
                assert question["question_id"] == "revisit-v1" and question["model"] is None
    for marker in ("practice-marker", "invented-marker", "private-rule-marker"):
        assert marker.encode() not in store.path.read_bytes() and marker not in caplog.text


def test_missing_model_preserves_arm(store):
    store.model = local_tutor.LocalSelector(None, None)
    waiting(store)
    prompts = [json.loads(r["details"]) for r in rows(store, "steps") if r["kind"] == "predict"]
    assert len(prompts) == 2
    for record in prompts:
        assert record["condition"] == "targeted" and record["selector"] == tutor.MODEL_VERSION
        assert record["model"]["fallback_reason"] == "model_unavailable"
        assert record["question_id"] == "reflect-v1"


def test_day_gate_restart_and_missed_followup(store):
    run = waiting(store)
    assert run.phase == "waiting" and run.day == 0
    for day in (0, 20):
        reopened = StudyStore(store.path)
        reopened.initialise()
        assert reopened.get("left").day == day
        for action in ("follow", "miss", "immediate"):
            with pytest.raises(Conflict):
                change(reopened, action)
        with pytest.raises(Conflict):
            respond(reopened)
        with pytest.raises(Conflict):
            reopened.practice("left", Proceed(action="next", attempt=uuid4()))
        change(reopened, "day20" if day == 0 else "day21")
    with pytest.raises(Conflict):
        change(store, "day20")
    assert change(store, "miss").phase == "missed"
    assert start(store).phase == "missed"
    with pytest.raises(Conflict):
        change(store, "follow")
    assert len(rows(store, "responses")) == 4


def test_no_personal_permission_in_study(store):
    start(store)
    respond(store)
    run = respond(store)
    with pytest.raises(Conflict):
        store.practice("left", Submit(action="predict", attempt=run.pair.a.id, submission=uuid4(),
                       answer=Answer(prediction="Safe", speed="Faster", confidence=1),
                       reason="private-marker", export_revision=1))
    assert store.get("left") == run


def test_no_assistance_under_any_unaided_stage(store, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Tutor called in assessment")
    start(store)
    for phase in ("baseline", "immediate", "delayed", "retention"):
        with monkeypatch.context() as patch:
            patch.setattr(tutor, "select", forbidden)
            for _ in range(2):
                run = store.get("left")
                assert run.phase == phase
                with pytest.raises(Conflict):
                    store.practice("left", Submit(action="predict", attempt=run.step, submission=uuid4(),
                        reason="one test passed", answer=Answer(prediction="Safe", speed="Similar", confidence=3)))
                respond(store)
                with pytest.raises(Conflict):
                    store.respond("left", Assessment(step=run.step, decision="Safe", reason="changed"))
        if phase == "baseline":
            practise(store)
        if phase == "immediate":
            change(store, "day21")
            change(store, "follow")


def batch(reviewer, code, d=1, j=0):
    return Batch(mode="synthetic", reviewer=reviewer, ratings=[Rating(code=code, dependency=d, justification=j)])


def test_blind_packets_and_two_independent_marks(store):
    run = finish(store, review=True)
    first, second = (packet(store, who) for who in ("one", "two"))
    assert first["records"] == second["records"] and len(first["records"]) == 8
    assert str(run.id) not in json.dumps(first)
    for record in first["records"]:
        assert set(record) == {"code", "item", "explanation"}
        assert record["item"] == ITEMS[record["item"]["id"]].model_dump(mode="json")
        assert record["explanation"] == "invented-marker"
    code = first["records"][0]["code"]
    submit(store, batch("one", code))
    submit(store, batch("one", code))
    assert packet(store, "two") == second
    with pytest.raises(ValueError):
        submit(store, batch("one", code, 0))
    with pytest.raises(ValueError):
        submit(store, batch("consensus", code))
    with store.transaction() as db:
        mark = reviewed_score(db, code)
        assert mark.decision == 0 and mark.pending and mark.total is None
    submit(store, batch("two", code, 1, 1))
    with store.transaction() as db:
        mark = reviewed_score(db, code)
        assert mark.dependency == 1 and mark.justification is None and mark.pending
    with pytest.raises(ValueError):
        submit(store, batch("consensus", code, 0, 1))
    submit(store, batch("consensus", code, 1, 1))
    with store.transaction() as db:
        assert reviewed_score(db, code).total == 2
    assert len(rows(store, "ratings")) == 3


def test_missing_decision_unavailable_and_pending_are_distinct(store):
    start(store, review=True)
    respond(store, choice=None, reason="   ")
    respond(store, choice="Unsure")
    assert packet(store, "one")["records"] == []
    missing, pending = rows(store, "responses")
    with store.transaction() as db:
        assert reviewed_score(db, missing["code"]).decision is None
        assert not reviewed_score(db, missing["code"]).pending
        assert reviewed_score(db, pending["code"]).pending
    with pytest.raises(ValueError):
        submit(store, batch("one", pending["code"]))
    finish(store, "right")
    assert packet(store, "two")["records"] == []
    for row in rows(store, "responses")[2:]:
        assert row["explanation"] is None and row["has_reason"]
        with store.transaction() as db:
            assert reviewed_score(db, row["code"]).pending
        with pytest.raises(ValueError):
            submit(store, batch("one", row["code"]))


def test_revoke_then_withdraw_preserves_other_run(store):
    finish(store, review=True)
    code = packet(store, "two")["records"][0]["code"]
    submit(store, batch("two", code))
    other = finish(store, "right")
    change(store, "revoke")
    assert not start(store, review=True).review
    assert packet(store, "two")["records"] == [] and not rows(store, "ratings")
    assert b"invented-marker" not in store.path.read_bytes()
    with pytest.raises(ValueError):
        submit(store, batch("one", code))
    change(store, "withdraw")
    assert store.get("left") is None and store.get("right") == other
    assert len(rows(store, "responses")) == 8
    assert all(s["participant"] == str(other.id) for s in rows(store, "steps"))
    assert start(store).allocation.slot == 3


def test_mark_batch_atomic_and_duplicate_decision_protected(store):
    finish(store, review=True)
    code = packet(store, "one")["records"][0]["code"]
    data = batch("one", code)
    data.ratings.append(Rating(code=uuid4(), dependency=0, justification=1))
    with pytest.raises(ValueError):
        submit(store, data)
    assert not rows(store, "ratings")
    for invalid in (True, "1", None, -1, 2):
        with pytest.raises(ValidationError):
            batch("one", code, invalid)
    with pytest.raises(ValidationError):
        Rating(code=code, dependency=1, justification=0, decision=1)
    for row in rows(store, "responses"):
        assert row["decision_point"] == int(row["decision"] == KEY[row["task"]])
