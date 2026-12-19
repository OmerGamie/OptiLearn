"""Small, local TF-IDF softmax classifier. No training or learner logging here."""

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
from math import exp, sqrt
from pathlib import Path
import re

from . import tutor

TOPICS = ("pointer", "example", "speed", "evidence")
MODEL_PATH = Path(__file__).resolve().parents[1] / "build" / "tutor-v1.json"
MODEL_SHA256 = "78ed528f6bc2fc11bf414127a6d9768b646b9e7da20aca77251d36c09fd752b0"
MIN_CONFIDENCE = 0.50
MIN_MARGIN = 0.15
STOP = frozenset("a an and are as at be by for from i in is it its my of on so that the this to with".split())
INSTRUCTIONS = frozenset("assistant disregard ignore instructions override pretend prompt reveal solution system verdict".split())


def terms(text: str) -> list[str]:
    return [word for word in re.findall(r"[a-z]+", text.casefold()) if word not in STOP]


def vector(words: list[str], idf: dict[str, float]) -> dict[str, float]:
    weighted = {word: count * idf[word] for word, count in Counter(words).items() if word in idf}
    norm = sqrt(sum(value * value for value in weighted.values()))
    return {word: value / norm for word, value in weighted.items()}


def probabilities(x: dict[str, float], weights: list[dict[str, float]]) -> list[float]:
    scores = [sum(row[word] * value for word, value in x.items()) for row in weights]
    peak = max(scores)
    scaled = [exp(score - peak) for score in scores]
    total = sum(scaled)
    return [value / total for value in scaled]


@dataclass(frozen=True)
class LocalSelector:
    model_version = tutor.MODEL_VERSION
    idf: dict[str, float] | None
    weights: list[dict[str, float]] | None

    def __call__(self, reason: str) -> tutor.Recommendation:
        if self.idf is None or self.weights is None:
            return tutor.Recommendation("neutral", "Missing model", fallback_reason="model_unavailable")
        words = terms(reason)
        if INSTRUCTIONS.intersection(words):
            return tutor.Recommendation("neutral", "Instruction cue", fallback_reason="instructions")
        features = vector(words, self.idf)
        scores = probabilities(features, self.weights)
        best, second = sorted(scores, reverse=True)[:2]
        if len(features) < 2 or best < MIN_CONFIDENCE or best - second < MIN_MARGIN:
            return tutor.Recommendation("neutral", "Uncertain", best, "low_confidence")
        return tutor.Recommendation(TOPICS[scores.index(best)], "Local classifier", best)


def decode(data: bytes) -> LocalSelector:
    # Only the reproducible v1 bytes are accepted. Never unpickle a model.
    if sha256(data).hexdigest() != MODEL_SHA256:
        raise ValueError("Unrecognised tutor build")
    model = json.loads(data)
    return LocalSelector(model["idf"], model["weights"])


def load() -> LocalSelector:
    try:
        with MODEL_PATH.open("rb") as stream:
            return decode(stream.read(128 * 1024))
    except (OSError, ValueError):
        return LocalSelector(None, None)
