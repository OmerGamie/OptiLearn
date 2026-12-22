"""Independent arithmetic and read-only analysis checks on invented data."""

import json
from pathlib import Path
import subprocess
import sys

import pytest

from optilearn.analysis import document, encode, replay, study_summary
from optilearn.report import Case, Practice, Response, agreement, pair_result, summarise
from optilearn.report_examples import REPORT_EXAMPLES, examples
from optilearn.review import Batch, Rating, packet, submit
from test_study import change, finish, start, store, waiting


def test_published_score_from_rows_and_effect_of_removing_resolution():
    """Reconstruct the worked example from the released rows, without trusting summary."""
    source = Path(__file__).resolve().parents[1] / "docs/evidence/p43-synthetic-mixed.json"
    data = json.loads(source.read_bytes())
    cases = [Case.model_validate(c) for c in data["cases"]]
    assert summarise(cases) == data["summary"]
    assert [pair_result(c, "delayed") for c in cases] == [
        (2, None), (2, None), (2.5, None), (1.5, None),
        (None, "missed"), (None, "unavailable"), (None, "disputed"), (None, "partial"),
    ]
    third = cases[2]
    assert (third.condition, third.immediate) == ("targeted", "transfer-y")
    frames, prices = [r for r in third.responses if r.stage == "delayed"]
    assert (frames.task, frames.decision_point, frames.score.total) == ("frames-v1", 1, 2)
    assert (prices.task, prices.decision_point, prices.score.total) == ("prices-v1", 1, 3)
    assert frames.marks == {"one": (0, 1), "two": (1, 1), "consensus": (0, 1)}
    # A disputed dependency leaves justification intact. No single-task substitution.
    del frames.marks["consensus"]
    assert frames.score.dependency is None and frames.score.justification == 1
    assert pair_result(third, "delayed") == (None, "disputed")
    changed = summarise(cases)
    assert changed["arms"]["targeted"]["stages"]["delayed"]["mean"] == 2
    assert changed["agreement"] == data["summary"]["agreement"]
    del frames.marks["two"]
    assert frames.score.justification is None
    assert pair_result(third, "delayed") == (None, "pending")


def test_hand_worked_mixed():
    result = summarise(examples("mixed"))
    assert result["assigned"] == 8
    assert result["responses"] == 57
    delayed = result["delayed"]
    assert (delayed["complete"], delayed["excluded"], delayed["mean"]) == (4, 4, 2)
    assert (delayed["correct"], delayed["decisions"], delayed["missing"]) == (10, 13, 3)
    assert delayed["exclusions"] == dict(missed=1, outstanding=0, partial=1, missing_decision=0,
                                         missing_reason=0, unavailable=1, pending=0, disputed=1)
    targeted, general = (result["arms"][k] for k in ("targeted", "general"))
    for arm, scores, changed, bounds in ((targeted, [2, 2.5], 3, [1.125, 2.625]),
                                         (general, [2, 1.5], 1, [0.875, 2.375])):
        d = arm["stages"]["delayed"]
        assert d["mean"] == sum(scores) / 2
        assert d["bounds"] == bounds
        assert (d["complete"], d["assigned"]) == (2, 4)
        assert arm["practice"] == dict(expected=8, first=8, final=8, first_correct=4, final_correct=4 + changed,
                                       first_confidence=2.5, final_confidence=3.5, kept=4, revised=4,
                                       changed=changed, pending=0)
        for form in arm["forms"]["delayed"].values():
            assert (form["assigned"], form["complete"]) == (2, 1)
    assert result["difference"] == 0.5
    assert targeted["stages"]["baseline"]["missing"] == 1
    assert targeted["stages"]["retention"]["decisions"] == 4
    # The reconciled dependency and unresolved justification each retain one original mismatch.
    for key, kappa in (("dependency", 18 / 23), ("justification", 0.8)):
        assert result["agreement"][key] == dict(paired=10, agreed=9, proportion=.9, kappa=pytest.approx(kappa))


@pytest.mark.parametrize("example,assigned,complete", [("empty", 0, 0), ("partial", 4, 0), ("complete", 8, 8)])
def test_cohorts(example, assigned, complete):
    s = summarise(examples(example))
    assert s["assigned"] == assigned
    assert s["delayed"]["complete"] == complete
    assert s["delayed"]["excluded"] == assigned - complete
    assert (s["difference"] is None) == (not complete)
    assert (s["delayed"]["mean"] is None) == (not complete)
    if complete:
        assert s["agreement"]["dependency"]["paired"] == 64
        assert s["delayed"]["mean"] == 15 / 8
    if not assigned:
        assert s["agreement"]["dependency"] == dict(paired=0, agreed=0, proportion=None, kappa=None)
        assert s["delayed"]["bounds"] is None
        assert s["arms"]["general"]["practice"]["final_confidence"] is None


@pytest.mark.parametrize("edit,issue", [
    (dict(decision_point=None), "missing_decision"),
    (dict(reason="missing", marks={}), "missing_reason"),
    (dict(reason="unavailable", marks={}), "unavailable"),
    (dict(marks={}), "pending"),
    (dict(marks={"two": [1, 0]}), "pending"),
    (dict(marks={"one": [0, 0], "two": [0, 1]}), "disputed"),
])
def test_either_incomplete_task_excludes_the_pair_even_with_all_other_stages(edit, issue):
    for index in (4, 5):
        case = examples("complete")[0].model_dump()
        case["responses"][index].update(edit)
        result = summarise([Case.model_validate(case)])
        d = result["delayed"]
        assert d["exclusions"][issue] == sum(d["exclusions"].values()) == 1
        assert d["excluded"] == 1 and d["mean"] is None and result["difference"] is None
        assert d["decisions"] == (1 if issue == "missing_decision" else 2)


@pytest.mark.parametrize("source", [0, 2, 4, 6])
def test_reject_duplicate_or_substitute_versions(source):
    case = examples("complete")[0].model_dump()
    case["responses"][5]["task"] = case["responses"][source]["task"]
    with pytest.raises(ValueError):
        Case.model_validate(case)


def test_zero_is_observed_and_constant_agreement_is_undefined():
    case = examples("complete")[0].model_dump()
    for i in (4, 5):
        case["responses"][i].update(decision_point=0, marks={"one": (0, 0), "two": (0, 0)})
    c = Case.model_validate(case)
    assert summarise([c])["delayed"]["mean"] == 0
    assert agreement(c.responses[4:6], 0) == dict(paired=2, agreed=2, proportion=1, kappa=None)


def test_malformed_reconciliation_and_extra_text_rejected():
    row = examples("mixed")[0].responses[4].model_dump()
    for marks in ({"consensus": [0, 0]}, {**row["marks"], "consensus": [0, 1]}, {"one": [0, 2]}):
        with pytest.raises(ValueError):
            Response.model_validate(dict(row, marks=marks))
    with pytest.raises(ValueError):
        Response.model_validate(dict(row, explanation="unexpected"))


def test_unfinished_practice_has_no_final_choice():
    case = examples("mixed")[0].model_copy(update={"practice": (
        Practice(task="sensor-a-v1", first=1, confidence=2),)})
    p = summarise([case])["arms"]["targeted"]["practice"]
    assert (p["first"], p["final"], p["pending"], p["final_confidence"]) == (1, 0, 1, None)


@pytest.mark.parametrize("name", REPORT_EXAMPLES)
def test_cli_recomputes_from_examples_ignoring_claimed_summary(name):
    cmd = [sys.executable, "-m", "optilearn.analysis"]
    output = subprocess.check_output([*cmd, "--example", name])
    assert output == encode(document(name, examples(name))).encode()
    data = json.loads(output)
    assert data["mode"] == "synthetic"
    data["summary"] = {"difference": 999}
    assert subprocess.check_output([*cmd, "--replay"], input=json.dumps(data).encode()) == output
    with pytest.raises(ValueError):
        replay(json.dumps(dict(data, mode="practice")))


def test_disposable_study_snapshot_and_erasure(store):
    assert study_summary(store.path)["summary"]["assigned"] == 0
    run = finish(store, review=True)
    waiting(store, "pending")
    start(store, "early")
    assert study_summary(store.path)["summary"]["delayed"]["exclusions"]["outstanding"] == 2
    for reviewer in ("one", "two"):
        records = packet(store, reviewer)["records"]
        submit(store, Batch(mode="synthetic", reviewer=reviewer, ratings=[
            Rating(code=row["code"], dependency=1, justification=1) for row in records]))
        result = study_summary(store.path)["summary"]
        if reviewer == "one":
            assert result["delayed"]["exclusions"]["pending"] == 1
    assert result["delayed"]["mean"] == 2 and result["delayed"]["complete"] == 1
    assert result["agreement"]["dependency"]["paired"] == 8
    assert result["arms"][run.allocation.condition]["practice"]["changed"] == 0
    before = store.path.read_bytes()
    output = subprocess.check_output([sys.executable, "-m", "optilearn.analysis", "--study", store.path])
    assert before == store.path.read_bytes()
    assert json.loads(output)["summary"] == result
    for value in (str(run.id), "marker", "left", "cases", records[0]["code"], str(store.path), "session"):
        assert value.encode() not in output
    change(store, "revoke")
    after = study_summary(store.path)["summary"]
    assert after["delayed"]["exclusions"]["unavailable"] == 1
    assert after["agreement"]["dependency"]["paired"] == 0
    change(store, "withdraw")
    assert study_summary(store.path)["summary"]["assigned"] == 2


def test_missing_file_cannot_be_created_or_leaked(tmp_path):
    missing = tmp_path / "sensitive.sqlite3"
    result = subprocess.run([sys.executable, "-m", "optilearn.analysis", "--study", missing], capture_output=True)
    assert result.returncode and not missing.exists()
    assert not result.stdout and b"sensitive" not in result.stderr
