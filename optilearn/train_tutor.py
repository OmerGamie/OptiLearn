"""Developer-only training and paired held-out evaluation on synthetic text."""

from collections import Counter
import csv
from dataclasses import dataclass
from hashlib import sha256
import json
from math import log
from pathlib import Path

from . import local_tutor as local, tutor
from .missions import SENSOR_A

CORPUS = Path(__file__).with_name("tutor_corpus_v1.tsv")
SPLIT = "seed-groups-v1"
EPOCHS = 240
L2 = 0.002


@dataclass(frozen=True)
class Example:
    id: str
    topic: str
    text: str


def split() -> tuple[list[Example], list[Example]]:
    """Assign the whole seed row before expanding its two authored variants."""
    partitions = {"train": [], "test": []}
    seeds, seen = set(), set()
    with CORPUS.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            seed, topic = row["seed"], row["topic"]
            if not seed or seed in seeds or topic not in local.TOPICS:
                raise ValueError("Invalid seed or topic")
            seeds.add(seed)
            group = partitions[row["split"]]
            for field in ("first", "paraphrase"):
                text = row[field]
                normalised = tuple(local.terms(text))
                if not normalised or normalised in seen:
                    raise ValueError(f"Empty or duplicate example at {seed}")
                seen.add(normalised)
                group.append(Example(f"{seed}-{field}", topic, text))
    for examples in partitions.values():
        if set(e.topic for e in examples) != set(local.TOPICS):
            raise ValueError("Each partition must cover every topic")
    return partitions["train"], partitions["test"]


def train(examples: list[Example]) -> bytes:
    """Fit vocabulary, smoothed IDF and L2-regularised multinomial logistic regression."""
    docs = [local.terms(e.text) for e in examples]
    n = len(docs)
    counts = Counter(word for words in docs for word in set(words))
    idf = {word: 1 + log((n + 1) / (counts[word] + 1)) for word in sorted(counts)}
    samples = [(local.vector(doc, idf), local.TOPICS.index(e.topic))
               for doc, e in zip(docs, examples, strict=True)]
    weights = [dict.fromkeys(idf, 0.0) for _ in local.TOPICS]
    for _ in range(EPOCHS):
        gradient = [dict.fromkeys(idf, 0.0) for _ in local.TOPICS]
        for x, label in samples:
            for k, probability in enumerate(local.probabilities(x, weights)):
                error = probability - (k == label)
                for word, value in x.items():
                    gradient[k][word] += error * value
        for row, grad in zip(weights, gradient, strict=True):
            for word in row:
                row[word] -= grad[word] / n + L2 * row[word]

    def rounded(row):
        return {word: round(value, 8) for word, value in row.items()}

    model = dict(version=tutor.MODEL_VERSION, topics=local.TOPICS, split=SPLIT,
                 idf=rounded(idf), weights=[rounded(row) for row in weights])
    return (json.dumps(model, sort_keys=True, separators=(",", ":")) + "\n").encode()


def evaluate(test: list[Example], selector: tutor.Selector) -> dict:
    # Rows are true labels. The last column is a neutral question, counted as a miss.
    topics = local.TOPICS
    matrix = [[0] * (len(topics) + 1) for _ in topics]
    outcomes = {}
    for example in test:
        choice = tutor.select(mode="practice", task_id=SENSOR_A.id, stage="review",
                              reason=example.text, selector=selector)
        predicted = next((i for i, name in enumerate(topics) if tutor.BANK[name] == choice.question),
                         len(topics))
        matrix[topics.index(example.topic)][predicted] += 1
        outcomes[example.id] = choice.question.id
    f1 = []
    for i, row in enumerate(matrix):
        f1.append(2 * row[i] / (sum(row) + sum(other[i] for other in matrix)))
    fallback = sum(row[-1] for row in matrix)
    return dict(matrix=matrix, macro_f1=sum(f1) / len(f1), neutral=fallback,
                fallback_rate=fallback / len(test), coverage=1 - fallback / len(test),
                question_ids=outcomes)


def main():
    training, test = split()
    data = train(training)
    selector = local.decode(data)
    local.MODEL_PATH.parent.mkdir(exist_ok=True)
    local.MODEL_PATH.write_bytes(data)
    report = dict(
        training="train-v1", command="python -m optilearn.train_tutor",
        corpus=CORPUS.name, corpus_sha256=sha256(CORPUS.read_bytes()).hexdigest(), split=SPLIT,
        epochs=EPOCHS, l2=L2, min_confidence=local.MIN_CONFIDENCE, min_margin=local.MIN_MARGIN,
        train_counts=Counter(e.topic for e in training), test_counts=Counter(e.topic for e in test),
        model_sha256=sha256(data).hexdigest(), bank=tutor.BANK_VERSION,
        topics=local.TOPICS, columns=(*local.TOPICS, "neutral"),
        selectors={tutor.MODEL_VERSION: evaluate(test, selector), tutor.RULES_VERSION: evaluate(test, tutor.rules)},
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
