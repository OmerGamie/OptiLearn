import pytest

from optilearn.reference import Run, Step, Storage, compare


def test_separate_storage():
    result = compare([2, 3, 4], storage=Storage.SEPARATE, factor=2)
    assert result.original.output == result.candidate.output == (4, 5, 6)
    assert result.first_divergence is None
    assert result.original.cached is None
    assert result.candidate.cached == 2
    assert [s.addend for s in result.original.steps] == [2, 2, 2]
    assert [s.source for s in result.original.steps] == ["*factor"] * 3
    assert [s.source for s in result.candidate.steps] == ["cached"] * 3


def test_shared_storage_reloads_the_written_cell_only_in_original():
    values = [2, 3, 4]
    result = compare(values, storage=Storage.SHARED)
    assert result.original.output == (4, 7, 8)
    assert result.candidate.output == (4, 5, 6)
    assert result.first_divergence == 1
    assert result.original.cached is None
    assert result.candidate.cached == 2
    assert result.original.steps == (
        Step(0, (2, 3, 4), "*factor", 2, (4, 3, 4)),
        Step(1, (4, 3, 4), "*factor", 4, (4, 7, 4)),
        Step(2, (4, 7, 4), "*factor", 4, (4, 7, 8)),
    )
    assert result.candidate.steps == (
        Step(0, (2, 3, 4), "cached", 2, (4, 3, 4)),
        Step(1, (4, 3, 4), "cached", 2, (4, 5, 4)),
        Step(2, (4, 5, 4), "cached", 2, (4, 5, 6)),
    )
    changes = [(s.out_read, s.out_write) for s in result.original.steps]
    assert changes == [(2, 4), (3, 7), (4, 8)]
    assert values == [2, 3, 4]
    assert compare(values, storage=Storage.SHARED) == result


@pytest.mark.parametrize(
    "storage, factor", [(Storage.SEPARATE, 2), (Storage.SHARED, None)]
)
def test_empty_skips_all_loads(storage, factor):
    result = compare([], storage=storage, factor=factor, n=0)
    assert result.original == result.candidate == Run(cached=None, steps=(), output=())
    assert result.first_divergence is None


@pytest.mark.parametrize(
    "storage, factor, total",
    [(Storage.SEPARATE, 2, 4), (Storage.SEPARATE, 5, 7), (Storage.SHARED, None, 4)],
)
def test_one_reading_has_no_later_load(storage, factor, total):
    result = compare([2], storage=storage, factor=factor, n=1)
    assert result.original.output == result.candidate.output == (total,)
    assert result.first_divergence is None


def test_zero_cached_is_a_real_value():
    result = compare((0, 99), storage=Storage.SHARED)
    assert result.original.output == result.candidate.output == (0, 99)
    assert result.candidate.cached == 0
    assert result.candidate.steps[1].source == "cached"
    assert result.first_divergence is None


def test_maximum_inputs_do_not_limit_output_values():
    result = compare([99] * 8, storage=Storage.SHARED, n=8)
    assert result.original.output == (198,) + (297,) * 7
    assert result.candidate.output == (198,) * 8


@pytest.mark.parametrize("n", [-1, 0, 2, 9, 1.0, True, "1"])
def test_invalid_or_inconsistent_length(n):
    with pytest.raises(ValueError):
        compare([2], storage=Storage.SHARED, n=n)


def test_oversized_array():
    with pytest.raises(ValueError):
        compare([0] * 9, storage=Storage.SHARED)


@pytest.mark.parametrize("value", [-1, 100, 0.5, True, "2", None])
def test_invalid_reading_or_separate_factor(value):
    with pytest.raises(ValueError):
        compare([value], storage=Storage.SHARED)
    with pytest.raises(ValueError):
        compare([2], storage=Storage.SEPARATE, factor=value)


def test_reject_ambiguous_contracts():
    with pytest.raises(ValueError):
        compare([2], storage=Storage.SHARED, factor=2)
    with pytest.raises(ValueError):
        compare([2], storage="other")
