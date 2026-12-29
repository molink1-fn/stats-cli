"""Класс Dataset: числовой ряд с альтернативными конструкторами."""

import json
import math
from collections.abc import Iterable, Iterator
from pathlib import Path

from ..decorators import log_calls, retry
from ..exceptions import DataFormatError, EmptyDataError
from ..factories import Transform
from .statistics import compute_statistics


def _to_number(raw: object, place: str) -> float:
    """Превращает значение в конечное число или бросает DataFormatError."""
    try:
        if isinstance(raw, bool):
            raise ValueError
        number = float(raw)
    except (TypeError, ValueError, OverflowError):
        raise DataFormatError(f"{place}: не число: {raw!r}") from None
    if not math.isfinite(number):
        raise DataFormatError(f"{place}: значение должно быть конечным")
    return number


@retry(times=3, exceptions=(PermissionError, TimeoutError))
@log_calls
def _read_text(path: Path) -> str:
    """Читает файл в UTF-8, повторяя попытку при временных ошибках."""
    return path.read_text(encoding="utf-8-sig")


class Dataset:
    """Числовой ряд, ведущий себя как последовательность."""

    def __init__(
        self, values: Iterable[float], name: str = "dataset"
    ) -> None:
        self._values = [float(x) for x in values]
        self._history: list[str] = []
        self.name = name

    @classmethod
    def from_string(cls, text: str, name: str = "string") -> "Dataset":
        """Создаёт ряд из строки: числа через пробел или перенос строки.

        Всё после символа ``#`` в строке считается комментарием.
        """
        values = [
            _to_number(token, f"строка {number}")
            for number, line in enumerate(text.splitlines(), start=1)
            for token in line.split("#", 1)[0].split()
        ]
        if not values:
            raise EmptyDataError("Во входных данных нет чисел")
        return cls(values, name=name)

    @classmethod
    def from_file(cls, path: str | Path) -> "Dataset":
        """Создаёт ряд из файла ``.txt`` или ``.json`` (список чисел)."""
        path = Path(path)
        try:
            text = _read_text(path)
        except UnicodeDecodeError:
            raise DataFormatError(f"{path}: файл не в UTF-8") from None
        if path.suffix.lower() != ".json":
            return cls.from_string(text, name=path.name)
        try:
            data = json.loads(text)
        except json.JSONDecodeError as error:
            raise DataFormatError(f"{path}: неверный JSON: {error}") from None
        if not isinstance(data, list):
            raise DataFormatError(f"{path}: ожидается список чисел")
        if not data:
            raise EmptyDataError("Во входных данных нет чисел")
        values = [
            _to_number(item, f"элемент {index}")
            for index, item in enumerate(data)
        ]
        return cls(values, name=path.name)

    @property
    def values(self) -> list[float]:
        """Копия значений ряда."""
        return list(self._values)

    def __len__(self) -> int:
        return len(self._values)

    def __str__(self) -> str:
        shown = ", ".join(f"{x:g}" for x in self._values[:5])
        tail = ", ..." if len(self) > 5 else ""
        return f"Dataset '{self.name}' ({len(self)} знач.): [{shown}{tail}]"

    def __call__(self, transform: Transform) -> "Dataset":
        """Применяет преобразование к ряду и запоминает его имя."""
        self._values = transform(self.values)
        self._history.append(
            getattr(transform, "__name__", type(transform).__name__)
        )
        return self

    def __getitem__(self, index: int | slice):
        if isinstance(index, slice):
            return self.__class__(self._values[index], name=self.name)
        return self._values[index]

    def __iter__(self) -> Iterator[float]:
        return iter(self._values)

    def history(self) -> list[str]:
        """Имена применённых преобразований по порядку."""
        return list(self._history)

    def statistics(self) -> dict[str, float]:
        """Показатели текущего состояния ряда."""
        return compute_statistics(self.values)
