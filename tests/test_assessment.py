"""Public material, decision-only scoring and explicit reviewer input."""

from pathlib import Path

import pytest

from optilearn.assessment import FORMS, ITEMS
from optilearn.rubric import KEY, score


def test_bank_membership_and_learner_fields():
    assert set(FORMS) == {"baseline", "retention", "transfer-x", "transfer-y"}
    assert set(ITEMS) == set(KEY) == set.union(*(set(ids) for ids in FORMS.values()))
    assert len(ITEMS) == sum(map(len, FORMS.values())) == 8
    root = Path(__file__).resolve().parents[1] / "optilearn"
    for version, item in ITEMS.items():
        payload = item.model_dump()
        assert set(payload) == {"id", "title", "storage", "listing", "inputs", "question", "choices"}
        assert item.id == version and version.endswith("-v1")
        assert item.choices == ("Safe", "Unsafe", "Unsure")
        assert "which write" in item.question and "later read" in item.question
        assert "0–8" in item.inputs and "0 to 99" in item.inputs
        assert item.listing == (root / "items" / (version.split("-")[0] + ".c")).read_text()
        assert item.listing != (root / "sensor.c").read_text()
        assert "if (n == 0) return;" in item.listing
        for field, value in payload.items():
            if field != "choices":
                assert not any(word in value.lower() for word in
                               ("safe", "verdict", "solution", "counterexample", "rationale"))
    assert len({item.listing for item in ITEMS.values()}) == 6
    assert len({item.question for item in ITEMS.values()}) == 1


@pytest.mark.parametrize("form", FORMS)
@pytest.mark.parametrize("constant", ["Safe", "Unsafe"])
def test_constant_decision_ceiling(form, constant):
    # Even granting both reasoning points on every response, one decision is wrong.
    scores = [score(version, constant, has_reason=True, dependency=1, justification=1)
              for version in FORMS[form]]
    assert sorted(s.total for s in scores) == [2, 3]
    assert sum(s.decision for s in scores) == 1


def test_worked_and_unanswered():
    item = "frames-v1"
    missing = score(item)
    assert missing.decision is missing.dependency is missing.justification is missing.total is None
    assert not missing.pending and not missing.has_reason
    choice_only = score(item, "Unsafe")
    assert choice_only.decision == 1 and choice_only.total is None and not choice_only.pending
    pending = score(item, "Unsafe", has_reason=True)
    assert pending.pending and pending.dependency is pending.justification is pending.total is None
    partial = score(item, "Unsafe", has_reason=True, dependency=1)
    assert partial.pending and partial.total is None
    complete = score(item, "Unsafe", has_reason=True, dependency=1, justification=1)
    assert not complete.pending and complete.total == 3
    assert score(item, "Safe", has_reason=True, dependency=1, justification=0).total == 1
    assert score(item, "Unsure", has_reason=True, dependency=0, justification=0).total == 0
    assert score(item, has_reason=True, dependency=1, justification=1).total is None


def test_invalid_scores():
    with pytest.raises(KeyError):
        score("frames-v2", "Safe")
    with pytest.raises(ValueError):
        score("frames-v1", "yes")
    with pytest.raises(ValueError):
        score("frames-v1", has_reason=1)
    for field in ("dependency", "justification"):
        with pytest.raises(ValueError):
            score("frames-v1", **{field: 0})
        for invalid in (-1, 2, 0.5, True, "1"):
            with pytest.raises(ValueError):
                score("frames-v1", has_reason=True, **{field: invalid})
