"""Расчёт статистических показателей числового ряда."""

import math
from collections.abc import Sequence

from ..decorators import count_calls, log_calls, measure_time
from ..exceptions import EmptyDataError


def _require_data(values: Sequence[float]) -> None:
    """Бросает EmptyDataError, если ряд пуст."""
    if not values:
        raise EmptyDataError("Нет значений для расчёта")


def mean(values: Sequence[float]) -> float:
    """Возвращает среднее арифметическое."""
    _require_data(values)
    return math.fsum(values) / len(values)


def median(values: Sequence[float]) -> float:
    """Возвращает медиану."""
    _require_data(values)
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def variance(values: Sequence[float]) -> float:
    """Возвращает дисперсию генеральной совокупности."""
    center = mean(values)
    return math.fsum((x - center) ** 2 for x in values) / len(values)


def std_dev(values: Sequence[float]) -> float:
    """Возвращает стандартное отклонение."""
    return math.sqrt(variance(values))


def value_range(values: Sequence[float]) -> float:
    """Возвращает размах: максимум минус минимум."""
    _require_data(values)
    return max(values) - min(values)


@count_calls
@measure_time
@log_calls
def compute_statistics(values: Sequence[float]) -> dict[str, float]:
    """Возвращает словарь со всеми показателями ряда."""
    _require_data(values)
    return {
        "count": len(values),
        "min": min(values),
        "max": max(values),
        "mean": mean(values),
        "median": median(values),
        "variance": variance(values),
        "std_dev": std_dev(values),
        "range": value_range(values),
    }
