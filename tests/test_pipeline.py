"""Тесты класса-конвейера."""

import pytest

from statscli.factories import create_normalizer, create_outlier_filter
from statscli.pipeline import DataPipeline


@pytest.fixture
def pipeline():
    """Конвейер из фильтра выбросов и нормализации."""
    return DataPipeline([
        create_outlier_filter(50),
        create_normalizer("minmax"),
    ])


def test_process_applies_all_steps(pipeline, values):
    result = pipeline.process(values)
    assert (len(result), min(result), max(result)) == (7, 0.0, 1.0)


def test_process_does_not_mutate_input(pipeline, values):
    original = list(values)
    pipeline(values)
    assert values == original


def test_len_returns_number_of_steps(pipeline):
    assert len(pipeline) == 2


def test_iter_returns_transforms(pipeline):
    assert all(callable(step) for step in pipeline)


def test_str_lists_steps(pipeline):
    assert "outlier_filter(50) -> normalizer(minmax)" in str(pipeline)


def test_empty_pipeline_returns_same_values(values):
    assert DataPipeline().process(values) == values


def test_removed_keeps_order_and_duplicates():
    pipeline = DataPipeline([create_outlier_filter(1)])
    assert pipeline.removed([9, 1, 1, 1, 9]) == [9, 9]
