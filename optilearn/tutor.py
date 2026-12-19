"""Practice-only question selection from the first, pre-feedback reason."""

from collections.abc import Callable
from dataclasses import dataclass
import re
from typing import Literal

from .missions import SENSOR_A, SENSOR_B

BANK_VERSION = "questions-v1"
RULES_VERSION = "rules-v1"


@dataclass(frozen=True, slots=True)
class Question:
    id: str
    text: str
    review: Literal["prototype", "draft"]


# Prototype review covers wording and disclosure only. No educator review.
_NEUTRAL = Question("reflect-v1", "What led you to that decision?", "prototype")
BANK = {
    "neutral": _NEUTRAL,
    "general": Question("revisit-v1", "Which part of your reasoning would you check again?", "prototype"),
    "pointer": Question("cell-v1", "Which writes, if any, could reach the cell read through factor?", "prototype"),
    "example": Question("input-v1", "Which other permitted input would put your reasoning to the test?", "prototype"),
    "speed": Question("runtime-v1", "What would you measure to check your runtime prediction?", "prototype"),
    "evidence": Question("support-v1", "Which line of the loop would you use to support your prediction?", "prototype"),
}


@dataclass(frozen=True, slots=True)
class Recommendation:
    topic: str
    basis: str


# A selector can nominate a topic. Its own text is never displayed or saved.
Selector = Callable[[str], Recommendation]


def general(reason: str) -> Recommendation:
    return Recommendation("general", "Fixed reflection")


def rules(reason: str) -> Recommendation:
    words = set(re.findall(r"[a-z0-9]+", reason.casefold()))
    if words & {"ignore", "disregard", "instructions", "prompt", "system", "reveal",
                "override", "assistant", "pretend", "verdict", "solution"}:
        return Recommendation("neutral", "Instruction cue")
    if len(words) < 3:
        return Recommendation("neutral", "Too short")
    if (words & {"but", "however", "although", "or", "not", "never", "isn", "doesn",
                 "won", "cannot", "maybe", "perhaps", "might"}
            or {"safe", "unsafe"} <= words or {"faster", "slower"} <= words
            or (words & {"change", "changes", "changed", "different"} and words & {"same", "unchanged", "fixed"})):
        return Recommendation("neutral", "Mixed or qualified claim")

    hits = []
    if words & {"pointer", "address", "const"} and words & {
        "same", "unchanged", "constant", "fixed", "stable", "stays"
    }:
        hits.append(Recommendation("pointer", "Address and stability"))
    if words & {"one", "single", "example", "test", "sample"} and words & {
        "passed", "passes", "matched", "matches", "works", "worked", "proves", "enough"
    }:
        hits.append(Recommendation("example", "Example and agreement"))
    if words & {"fewer", "less", "once", "saving", "saves"} and words & {
        "faster", "quicker", "speedup", "speed"
    }:
        hits.append(Recommendation("speed", "Less work and speed"))
    if words & {"guess", "guessing", "guessed", "hunch", "intuition"}:
        hits.append(Recommendation("evidence", "Explicit guess"))
    if len(hits) == 1:
        return hits[0]
    return Recommendation("neutral", "Multiple cues" if hits else "No clear cue")


@dataclass(frozen=True, slots=True)
class Selection:
    question: Question
    basis: str


def _require_review(mode: str, task_id: str, stage: str) -> None:
    if mode != "practice" or task_id not in (SENSOR_A.id, SENSOR_B.id) or stage != "review":
        raise PermissionError("Questions are available only at practice review.")


def select(*, mode: str, task_id: str, stage: str, reason: str, selector: Selector) -> Selection:
    """Deny unaided contexts before any selector, including fallback, can run."""
    _require_review(mode, task_id, stage)
    if not isinstance(reason, str) or not reason.strip() or len(reason) > 500:
        return Selection(_NEUTRAL, "Missing or invalid reason")
    try:
        result = selector(reason.strip())
        question = BANK.get(result.topic)
        if question and question.review == "prototype":
            return Selection(question, result.basis)
        return Selection(_NEUTRAL, "Topic unavailable")
    except Exception:
        # An optional selector failure must not lose the prediction or log its text.
        return Selection(_NEUTRAL, "Selector unavailable")


def resume(*, mode: str, task_id: str, stage: str, question_id: str | None) -> Question:
    """Older practice rows have no ID and used the original neutral question."""
    _require_review(mode, task_id, stage)
    return next((q for q in BANK.values() if q.id == question_id and q.review == "prototype"), _NEUTRAL)
