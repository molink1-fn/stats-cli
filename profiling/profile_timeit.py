"""Замеры timeit: фабрики и оптимизация поиска отброшенных значений.

Запуск из корня проекта: python profiling/profile_timeit.py
"""

import random
import sys
import timeit
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from statscli import (  # noqa: E402
    DataPipeline,
    compute_statistics,
    create_normalizer,
    create_outlier_filter,
    create_range_filter,
)


def removed_naive(source: list[float], kept: list[float]) -> list[float]:
    """Прежняя реализация O(n*m): list.remove для каждого значения."""
    remaining = list(kept)
    removed = []
    for value in source:
        if value in remaining:
            remaining.remove(value)
        else:
            removed.append(value)
    return removed


def main() -> None:
    """Печатает две таблицы замеров."""
    random.seed(1)
    data = [random.gauss(50, 10) for _ in range(1000)]
    print("1000 вызовов на 1000 значений")
    cases = {
        "range_filter": create_range_filter(40, 60),
        "outlier_filter": create_outlier_filter(15),
        "normalizer(minmax)": create_normalizer("minmax"),
        "normalizer(zscore)": create_normalizer("zscore"),
        "compute_statistics": compute_statistics,
    }
    for name, func in cases.items():
        total = timeit.timeit(lambda: func(data), number=1000)
        print(f"  {name:<20} {total:8.4f} с   {total:8.4f} мс/вызов")

    print("Поиск отброшенных значений, 3 вызова")
    pipeline = DataPipeline([create_outlier_filter(15)])
    for size in (1_000, 10_000, 100_000):
        data = [random.gauss(50, 10) for _ in range(size)]
        kept = pipeline.process(data)
        old = timeit.timeit(lambda: removed_naive(data, kept), number=3) / 3
        new = timeit.timeit(lambda: pipeline.removed(data), number=3) / 3
        print(f"  n={size:<7} было {old:8.4f} с   стало {new:8.4f} с")


if __name__ == "__main__":
    main()
