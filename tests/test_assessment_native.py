"""Independent arithmetic for every item and differential checks of the C listings."""

import os
from pathlib import Path
from random import Random
import subprocess

import pytest

from optilearn import native
from optilearn.assessment import ITEMS
from optilearn.rubric import KEY

BUILD = Path(__file__).resolve().parents[1] / "build"

# Source subscript (None for a separate scalar), descending traversal, extra increment.
# Deliberately independent of the C harness and the decision key.
CONTRACTS = {
    "points-37-v1": (None, False, 0),
    "points-62-v1": (0, False, 0),
    "samples-18-v1": (0, False, 1),
    "samples-54-v1": (None, False, 1),
    "prices-v1": (-1, False, 0),
    "frames-v1": (-1, True, 0),
    "bins-v1": (0, False, 0),
    "levels-v1": (0, True, 0),
}

# Hand calculations in the lecturer notes, in array order even for descending loops.
EXAMPLES = {
    "points-37-v1": ((5, 1, 7), 3, (8, 4, 10), (8, 4, 10)),
    "points-62-v1": ((5, 1, 7), None, (10, 11, 17), (10, 6, 12)),
    "samples-18-v1": ((3, 8, 1), None, (7, 16, 9), (7, 12, 5)),
    "samples-54-v1": ((3, 8, 1), 4, (8, 13, 6), (8, 13, 6)),
    "prices-v1": ((6, 2, 5), None, (11, 7, 10), (11, 7, 10)),
    "frames-v1": ((6, 2, 5), None, (16, 12, 10), (11, 7, 10)),
    "bins-v1": ((4, 1, 9), None, (8, 9, 17), (8, 5, 13)),
    "levels-v1": ((4, 1, 9), None, (8, 5, 13), (8, 5, 13)),
}


def reference(item_id, values, separate):
    """Each cell is visited once. Derive both outputs without running either loop."""
    index, descending, extra = CONTRACTS[item_id]
    assert (separate is None) == (index is not None)
    assert len(values) <= 8
    numbers = values if separate is None else (*values, separate)
    assert all(type(x) is int and 0 <= x <= 99 for x in numbers)
    if not values:
        return (), ()
    initial = separate if index is None else values[index]
    candidate = tuple(x + initial + extra for x in values)
    if index is None:
        return candidate, candidate
    source = len(values) - 1 if index == -1 else index
    # At its own write the source becomes 2*initial + extra. Only later
    # destinations see the increment, with "later" defined in traversal order.
    original = list(candidate)
    later = range(source) if descending else range(source + 1, len(values))
    for i in later:
        original[i] += initial + extra
    return tuple(original), candidate


def cases(item_id):
    values, separate, _, _ = EXAMPLES[item_id]
    yield values, separate
    rng = Random(20261220)
    for n in range(9):
        inputs = [(0, (0,) * n), (99, (99,) * n), (37, tuple(range(n)))]
        for _ in range(4):
            inputs.append((rng.randrange(100), tuple(rng.randrange(100) for _ in range(n))))
        for scalar, values in inputs:
            yield values, scalar if CONTRACTS[item_id][0] is None else None


@pytest.mark.parametrize("item_id", ITEMS)
def test_reference_and_hand_calculation(item_id):
    item = ITEMS[item_id]
    index, _, _ = CONTRACTS[item_id]
    array = item_id.split("-")[0]
    if index is None:
        assert "a separate uint32_t cell" in item.storage
    else:
        subscript = "n - 1" if index == -1 else "0"
        assert f"&{array}[{subscript}]" in item.storage
    values, separate, original, candidate = EXAMPLES[item_id]
    assert reference(item_id, values, separate) == (original, candidate)
    assert (original == candidate) == (KEY[item_id] == "Safe")
    for values, separate in cases(item_id):
        original, candidate = reference(item_id, values, separate)
        if KEY[item_id] == "Safe" or len(values) < 2:
            assert original == candidate


@pytest.fixture
def runner():
    if os.getenv("OPTILEARN_SANITISE") == "1":
        binary = BUILD / "assessment-sanitised"
        assert binary.is_file()
    else:
        binary = BUILD / "assessment-check"
        if not binary.is_file():
            pytest.skip("Run make assessment to check the item listings")
    return binary


@pytest.mark.parametrize("item_id", ITEMS)
def test_both_c_outputs(runner, item_id):
    for values, separate in cases(item_id):
        expected = reference(item_id, values, separate)
        reply = "".join(" ".join(map(str, row)) + "\n" for row in expected)
        numbers = values if separate is None else (separate, *values)
        actual = native._run(runner, [item_id, *map(str, numbers)], timeout=2)
        assert actual == reply.encode("ascii"), (item_id, values, separate)


def test_harness_rejects_invalid_inputs(runner):
    for args in [
        [], ["unknown"], ["points-37-v1"], ["samples-54-v1", "100"],
        ["bins-v1", *(["0"] * 9)], ["points-37-v1", *(["0"] * 10)],
        *(["frames-v1", x] for x in ["", "00", "+1", "-1", "1 ", "100", "1.5", "x"]),
    ]:
        result = subprocess.run([runner, *args], timeout=2, capture_output=True)
        assert result.returncode == 2 and result.stdout == result.stderr == b""
