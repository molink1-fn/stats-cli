"""Анализ числовых рядов.

Dataset импортируется из ``statscli.analyzers.dataset``: фабрики зависят от
модуля statistics, поэтому реэкспорт здесь создал бы циклический импорт.
"""

from .statistics import (
    compute_statistics,
    mean,
    median,
    std_dev,
    value_range,
    variance,
)

__all__ = [
    "compute_statistics",
    "mean",
    "median",
    "std_dev",
    "value_range",
    "variance",
]
