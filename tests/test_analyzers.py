"""Тесты статистик и класса Dataset."""

import json

import pytest

from statscli.analyzers import compute_statistics, median
from statscli.analyzers.dataset import Dataset
from statscli.factories import create_outlier_filter


@pytest.mark.parametrize("key, expected", [
    ("count", 8),
    ("min", 2),
    ("max", 9),
    ("mean", 5),
    ("median", 4.5),
    ("variance", 4),
    ("std_dev", 2),
    ("range", 7),
])
def test_compute_statistics_values(key, expected):
    result = compute_statistics([2, 4, 4, 4, 5, 5, 7, 9])
    assert result[key] == pytest.approx(expected)


def test_median_of_odd_count():
    assert median([3, 1, 2]) == 2


def test_from_string_skips_comments():
    dataset = Dataset.from_string("1 2 # три\n4")
    assert dataset.values == [1, 2, 4]


def test_from_file_reads_text(values_file, values):
    assert Dataset.from_file(values_file).values == values


def test_from_file_reads_json(tmp_path):
    path = tmp_path / "data.json"
    path.write_text(json.dumps([1, 2.5]), encoding="utf-8")
    assert Dataset.from_file(path).values == [1.0, 2.5]


def test_classmethods_respect_inheritance():
    class Child(Dataset):
        """Наследник для проверки cls(...)."""

    child = Child.from_string("1 2 3")
    assert isinstance(child, Child)
    assert isinstance(child[:2], Child)


def test_len_and_getitem(values):
    dataset = Dataset(values)
    assert (len(dataset), dataset[0], dataset[-1]) == (8, 12.5, 13.5)


def test_str_is_readable(values):
    assert str(Dataset(values, "demo")).startswith("Dataset 'demo' (8")


def test_call_applies_transform_and_records_history(values):
    dataset = Dataset(values)(create_outlier_filter(50))
    assert len(dataset) == 7
    assert dataset.history() == ["outlier_filter(50)"]


def test_values_property_returns_copy():
    dataset = Dataset([1, 2])
    dataset.values.append(3)
    assert list(dataset) == [1, 2]


def test_statistics_of_dataset():
    assert Dataset([1, 3]).statistics()["mean"] == 2
