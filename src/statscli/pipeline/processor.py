"""Класс-конвейер последовательной обработки ряда."""

import logging
from collections.abc import Iterable, Iterator

from ..decorators import measure_time
from ..factories import Transform

logger = logging.getLogger(__name__)


class DataPipeline:
    """Применяет преобразования по очереди и логирует каждый шаг."""

    def __init__(self, transforms: Iterable[Transform] = ()) -> None:
        self._transforms = list(transforms)

    @measure_time
    def process(self, values: list[float]) -> list[float]:
        """Возвращает результат всех преобразований, не меняя вход."""
        current = list(values)
        for transform in self._transforms:
            before = len(current)
            current = transform(current)
            logger.debug(
                "[%s] было: %d, осталось: %d",
                transform.__name__, before, len(current),
            )
        return current

    def __call__(self, values: list[float]) -> list[float]:
        return self.process(values)

    def __len__(self) -> int:
        return len(self._transforms)

    def __iter__(self) -> Iterator[Transform]:
        return iter(self._transforms)

    def __str__(self) -> str:
        names = " -> ".join(t.__name__ for t in self) or "без преобразований"
        return f"DataPipeline: {names}"
