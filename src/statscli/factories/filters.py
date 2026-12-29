"""Фабрики-замыкания для фильтрации и преобразования числовых рядов.

Каждое преобразование принимает список и возвращает новый список,
не изменяя исходный.
"""

from collections.abc import Callable, Iterable

from ..analyzers.statistics import mean, median, std_dev

Transform = Callable[[list[float]], list[float]]

NORMALIZE_METHODS = ("minmax", "zscore")


def create_outlier_filter(threshold: float) -> Transform:
    """Убирает значения, отстоящие от медианы больше чем на threshold."""
    if threshold < 0:
        raise ValueError("threshold не может быть отрицательным")

    def outlier_filter(values: list[float]) -> list[float]:
        if not values:
            return []
        center = median(values)
        return [x for x in values if abs(x - center) <= threshold]

    outlier_filter.__name__ = f"outlier_filter({threshold})"
    return outlier_filter


def create_range_filter(
    min_v: float | None = None, max_v: float | None = None
) -> Transform:
    """Оставляет значения из отрезка [min_v, max_v]."""
    if min_v is not None and max_v is not None and min_v > max_v:
        raise ValueError("min_v не может быть больше max_v")

    def range_filter(values: list[float]) -> list[float]:
        return [
            x for x in values
            if (min_v is None or x >= min_v)
            and (max_v is None or x <= max_v)
        ]

    range_filter.__name__ = f"range_filter({min_v}, {max_v})"
    return range_filter


def create_normalizer(method: str) -> Transform:
    """Создаёт нормализацию: ``minmax`` или ``zscore``.

    Если все значения одинаковы, возвращаются нули.
    """
    if method not in NORMALIZE_METHODS:
        raise ValueError(f"Неизвестный метод нормализации: {method}")

    def normalizer(values: list[float]) -> list[float]:
        if not values:
            return []
        if method == "minmax":
            shift = min(values)
            scale = max(values) - shift
        else:
            shift = mean(values)
            scale = std_dev(values)
        if min(values) == max(values):
            return [0.0] * len(values)
        return [(x - shift) / scale for x in values]

    normalizer.__name__ = f"normalizer({method})"
    return normalizer


def create_pipeline(transforms: Iterable[Transform]) -> Transform:
    """Объединяет преобразования, применяя их слева направо."""
    steps = tuple(transforms)

    def pipeline(values: list[float]) -> list[float]:
        result = list(values)
        for step in steps:
            result = step(result)
        return result

    return pipeline
