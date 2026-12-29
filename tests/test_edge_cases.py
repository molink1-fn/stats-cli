"""Граничные случаи и обработка ошибок."""

import pytest

from statscli import DataFormatError, Dataset, EmptyDataError
from statscli.analyzers import compute_statistics
from statscli.factories import (
    create_normalizer,
    create_outlier_filter,
    create_range_filter,
)


@pytest.mark.parametrize("text", ["", "   \n", "# только комментарий"])
def test_empty_input_raises(text):
    with pytest.raises(EmptyDataError):
        Dataset.from_string(text)


@pytest.mark.parametrize("text", ["abc", "1,5", "nan", "inf"])
def test_invalid_number_raises(text):
    with pytest.raises(DataFormatError):
        Dataset.from_string(text)


@pytest.mark.parametrize("content, error", [
    ("{broken", DataFormatError),
    ('{"a": 1}', DataFormatError),
    ("[true]", DataFormatError),
    ('["x"]', DataFormatError),
    ("[]", EmptyDataError),
])
def test_bad_json_raises(tmp_path, content, error):
    path = tmp_path / "data.json"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(error):
        Dataset.from_file(path)


def test_non_utf8_file_raises(tmp_path):
    path = tmp_path / "data.txt"
    path.write_bytes(b"\xff\xfe\x00")
    with pytest.raises(DataFormatError):
        Dataset.from_file(path)


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        Dataset.from_file(tmp_path / "missing.txt")


def test_statistics_of_empty_data_raises():
    with pytest.raises(EmptyDataError):
        compute_statistics([])


def test_single_value_statistics():
    result = compute_statistics([5])
    assert (result["median"], result["std_dev"]) == (5, 0)


@pytest.mark.parametrize("method", ["minmax", "zscore"])
def test_normalizing_equal_values_avoids_division_by_zero(method):
    assert create_normalizer(method)([7, 7, 7]) == [0, 0, 0]


def test_boundary_values_pass_range_filter():
    assert create_range_filter(1, 3)([1, 3]) == [1, 3]


def test_value_exactly_at_threshold_is_kept():
    assert create_outlier_filter(1)([1, 2, 3]) == [1, 2, 3]
