"""Тесты фабрик фильтров и преобразований."""

import pytest

from statscli.factories import (
    create_normalizer,
    create_outlier_filter,
    create_pipeline,
    create_range_filter,
)


def test_outlier_filter_removes_outlier(values):
    assert 100.0 not in create_outlier_filter(50)(values)


def test_outlier_filter_does_not_mutate_input(values):
    original = list(values)
    create_outlier_filter(50)(values)
    assert values == original


@pytest.mark.parametrize("min_v, max_v, expected", [
    (2, 4, [2, 3, 4]),
    (None, 2, [1, 2]),
    (4, None, [4, 5]),
    (10, 20, []),
])
def test_range_filter_keeps_values_inside_bounds(min_v, max_v, expected):
    assert create_range_filter(min_v, max_v)([1, 2, 3, 4, 5]) == expected


def test_range_filters_are_independent():
    low = create_range_filter(max_v=2)
    high = create_range_filter(min_v=2)
    assert (low([1, 2, 3]), high([1, 2, 3])) == ([1, 2], [2, 3])


@pytest.mark.parametrize("method, expected", [
    ("minmax", [0.0, 0.5, 1.0]),
    ("zscore", [-1.224745, 0.0, 1.224745]),
])
def test_normalizer_scales_values(method, expected):
    result = create_normalizer(method)([1.0, 2.0, 3.0])
    assert result == pytest.approx(expected)


@pytest.mark.parametrize("transform", [
    create_outlier_filter(1),
    create_range_filter(0, 1),
    create_normalizer("minmax"),
])
def test_transforms_return_empty_for_empty_input(transform):
    assert transform([]) == []


def test_pipeline_applies_left_to_right():
    pipeline = create_pipeline([
        lambda data: [x + 1 for x in data],
        lambda data: [x * 10 for x in data],
    ])
    assert pipeline([1]) == [20]


@pytest.mark.parametrize("factory, args", [
    (create_outlier_filter, (-1,)),
    (create_range_filter, (5, 1)),
    (create_normalizer, ("unknown",)),
])
def test_factories_reject_bad_parameters(factory, args):
    with pytest.raises(ValueError):
        factory(*args)
