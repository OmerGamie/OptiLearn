"""Descriptive synthetic-v1 summaries. Inputs contain neither explanations nor answer keys."""

from collections import Counter
from statistics import mean
from typing import Annotated, Literal

from pydantic import Field, StrictBool, model_validator

from .assessment import FORMS
from .practice import Model
from .review import CRITERIA, Mark, Reviewer, final_marks
from .rubric import Score
from .study import ASSESSMENTS, Condition, Phase

ARMS = ("targeted", "general")
TRANSFERS = ("transfer-x", "transfer-y")
EXCLUSIONS = ("missed", "outstanding", "partial", "missing_decision", "missing_reason", "unavailable", "pending", "disputed")
Confidence = Annotated[int, Field(strict=True, ge=1, le=5)]


class Practice(Model):
    task: Literal["sensor-a-v1", "sensor-b-v1"]
    first: Mark
    confidence: Confidence
    action: Literal["keep", "revise"] | None = None
    final: Mark | None = None
    final_confidence: Confidence | None = None
    changed: StrictBool = False

    @model_validator(mode="after")
    def check_final(self):
        if (self.action is None) != (self.final is None) or (self.final is None) != (self.final_confidence is None):
            raise ValueError("Incomplete practice record")
        if self.changed and self.action != "revise":
            raise ValueError("Only revisions can change choices")
        if self.action and not self.changed and self.first != self.final:
            raise ValueError("Choice changed")
        if self.action == "keep" and self.confidence != self.final_confidence:
            raise ValueError("Keep retains confidence")
        return self


class Response(Model):
    stage: Literal["baseline", "immediate", "delayed", "retention"]
    task: str
    decision_point: Mark | None
    reason: Literal["missing", "available", "unavailable"]
    marks: dict[Reviewer, tuple[Mark, Mark]]

    @model_validator(mode="after")
    def check_marks(self):
        if self.marks and self.reason != "available":
            raise ValueError("No reviewable text")
        if "consensus" in self.marks:
            if not self.paired:
                raise ValueError("Two originals required")
            for a, b, c in zip(self.marks["one"], self.marks["two"], self.marks["consensus"]):
                if a == b and a != c:
                    raise ValueError("Agreed marks are immutable")
        return self

    @property
    def paired(self):
        return {"one", "two"} <= self.marks.keys()

    @property
    def score(self):
        return Score(self.decision_point, self.reason != "missing", *final_marks(self.marks))

    @property
    def issue(self):
        if self.reason == "missing":
            return "missing_reason"
        if self.reason == "unavailable":
            return "unavailable"
        if self.score.pending:
            return "disputed" if self.paired else "pending"
        return None


class Case(Model):
    condition: Condition
    immediate: Literal["transfer-x", "transfer-y"]
    phase: Phase
    responses: tuple[Response, ...]
    practice: tuple[Practice, ...]

    def form(self, stage):
        if stage == "immediate":
            return self.immediate
        if stage == "delayed":
            return TRANSFERS[1] if self.immediate == TRANSFERS[0] else TRANSFERS[0]
        return stage

    @model_validator(mode="after")
    def check_versions(self):
        for rows in (self.responses, self.practice):
            if len({r.task for r in rows}) != len(rows):
                raise ValueError("Repeated task version")
        for r in self.responses:
            if r.task not in FORMS[self.form(r.stage)]:
                raise ValueError("Wrong form or version")
            if self.phase == "missed" and r.stage in ("delayed", "retention"):
                raise ValueError("Missed follow-up includes follow-up data")
        return self


def average(values):
    return mean(values) if values else None


def pair_result(case, stage):
    rows = [r for r in case.responses if r.stage == stage]
    if not rows:
        return None, "missed" if stage == "delayed" and case.phase == "missed" else "outstanding"
    if {r.task for r in rows} != FORMS[case.form(stage)]:
        return None, "partial"
    if any(r.decision_point is None for r in rows):
        return None, "missing_decision"
    issues = {r.issue for r in rows}
    for issue in EXCLUSIONS:
        if issue in issues:
            return None, issue
    return mean(r.score.total for r in rows), None


def stage_summary(cases, stage):
    rows = [r for c in cases for r in c.responses if r.stage == stage]
    points = [r.decision_point for r in rows if r.decision_point is not None]
    results = [pair_result(c, stage) for c in cases]
    scores = [value for value, _ in results if value is not None]
    reasons = Counter(issue for _, issue in results if issue)
    assigned = len(cases)
    excluded = assigned - len(scores)
    return dict(assigned=assigned, submitted=len(rows), expected=2 * assigned,
                decisions=len(points), correct=sum(points), missing=2 * assigned - len(points),
                complete=len(scores), excluded=excluded, mean=average(scores),
                exclusions={k: reasons[k] for k in EXCLUSIONS},
                bounds=[(sum(scores) + excluded * edge) / assigned for edge in (0, 3)] if assigned else None)


def practice_summary(cases):
    first = [p for c in cases for p in c.practice]
    final = [p for p in first if p.action]
    return dict(expected=2 * len(cases), first=len(first), final=len(final),
                first_correct=sum(p.first for p in first), final_correct=sum(p.final for p in final),
                first_confidence=average([p.confidence for p in first]),
                final_confidence=average([p.final_confidence for p in final]),
                kept=sum(p.action == "keep" for p in final), revised=sum(p.action == "revise" for p in final),
                changed=sum(p.changed for p in final), pending=len(first) - len(final))


def agreement(rows, index):
    pairs = [(r.marks["one"][index], r.marks["two"][index]) for r in rows if r.paired]
    n = len(pairs)
    same = sum(a == b for a, b in pairs)
    left = sum(a for a, _ in pairs)
    right = sum(b for _, b in pairs)
    chance = left * right + (n - left) * (n - right)
    return dict(paired=n, agreed=same, proportion=same / n if n else None,
                kappa=(n * same - chance) / (n * n - chance) if chance != n * n else None)


def summarise(cases):
    arms = {}
    for arm in ARMS:
        group = [c for c in cases if c.condition == arm]
        stages = {s: stage_summary(group, s) for s in ASSESSMENTS}
        forms = {s: {f: stage_summary([c for c in group if c.form(s) == f], s)
                     for f in TRANSFERS} for s in ("immediate", "delayed")}
        arms[arm] = dict(stages=stages, forms=forms, practice=practice_summary(group))
    left, right = (arms[a]["stages"]["delayed"]["mean"] for a in ARMS)
    rows = [r for c in cases for r in c.responses]
    return dict(assigned=len(cases), arms=arms, delayed=stage_summary(cases, "delayed"),
                difference=left - right if left is not None and right is not None else None,
                responses=len(rows), agreement={k: agreement(rows, i) for i, k in enumerate(CRITERIA)})
