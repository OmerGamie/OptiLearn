"""Invented decision points and test marks, independent of every local session."""

from .report import Case, Practice, Response
from .study import ASSESSMENTS, allocate

REPORT_EXAMPLES = ("mixed", "partial", "complete", "empty")

# Each triple is decision point, dependency, justification, in assigned order.
DELAYED = (
    ((1, 1, 1), (0, 1, 0)),
    ((1, 1, 0), (1, 0, 1)),
    ((1, 0, 1), (1, 1, 1)),
    ((0, 0, 0), (1, 1, 1)),
    ((0, 1, 0), (1, 1, 1)),
    ((1, 0, 1), (1, 1, 0)),
    ((1, 1, 1), (0, 0, 0)),
    ((1, 0, 0), (0, 1, 1)),
)


def example_case(slot, complete):
    assignment = allocate(slot)
    phase = "complete" if complete else {5: "missed", 8: "delayed"}.get(slot, "complete")
    practice = (
        Practice(task="sensor-a-v1", first=1, confidence=3, action="keep", final=1, final_confidence=3),
        Practice(task="sensor-b-v1", first=0, confidence=2, action="revise", final=slot % 2,
                 final_confidence=4, changed=bool(slot % 2)),
    )
    responses = []
    limit = {"missed": 4, "delayed": 5}.get(phase, 8)
    for i, task in enumerate(assignment.tasks[:limit]):
        stage, pos = ASSESSMENTS[i // 2], i % 2
        point, dep, just = DELAYED[slot - 1][pos] if stage == "delayed" else ((i + slot) % 2, 1, pos)
        reason = "available"
        marks = {"one": (dep, just), "two": (dep, just)}
        if i == 4 and slot == 3:
            marks.update(two=(1, 1), consensus=(0, 1))
        if not complete:
            if stage != "delayed" or slot in (6, 8):
                marks = {}
            if slot == 6:
                reason = "unavailable"
            if slot == 7 and i == 4:
                marks["two"] = (1, 0)
            if slot == 5 and i == 0:
                point, reason = None, "missing"
        responses.append(Response(stage=stage, task=task, decision_point=point, reason=reason, marks=marks))
    return Case(condition=assignment.condition, immediate=assignment.immediate, phase=phase,
                responses=responses, practice=practice)


def examples(name):
    if name not in REPORT_EXAMPLES:
        raise ValueError("Unknown synthetic example")
    slots = {"empty": (), "partial": range(5, 9)}.get(name, range(1, 9))
    return tuple(example_case(slot, name == "complete") for slot in slots)
