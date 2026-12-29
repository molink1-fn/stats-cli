#!/usr/bin/env python3
"""Точка входа CLI калькулятора статистических показателей."""

import argparse
import json
import logging
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from statscli import (  # noqa: E402
    DataPipeline,
    Dataset,
    StatsError,
    __version__,
    create_normalizer,
    create_outlier_filter,
    create_range_filter,
)
from statscli.logger import setup_logging  # noqa: E402

EXIT_OK = 0
EXIT_FILE_ERROR = 1
EXIT_USAGE_ERROR = 2
EXIT_DATA_ERROR = 3

DEFAULT_THRESHOLD = 50.0
DEFAULT_OUTPUT = ROOT / "data" / "output.json"
LOG_FILE = ROOT / "data" / "app.log"

LABELS = {
    "count": "Количество",
    "min": "Минимум",
    "max": "Максимум",
    "mean": "Среднее",
    "median": "Медиана",
    "variance": "Дисперсия",
    "std_dev": "Станд. отклонение",
    "range": "Размах",
}

logger = logging.getLogger("statscli.cli")


def finite_float(text: str) -> float:
    """Тип argparse: конечное число."""
    try:
        number = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"не число: {text}") from None
    if not math.isfinite(number):
        raise argparse.ArgumentTypeError(f"нужно конечное число: {text}")
    return number


def non_negative_float(text: str) -> float:
    """Тип argparse: конечное число не меньше нуля."""
    number = finite_float(text)
    if number < 0:
        raise argparse.ArgumentTypeError("значение не может быть меньше 0")
    return number


def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="stats-cli",
        description="Калькулятор статистических показателей.",
        epilog="Коды выхода: 0 успех, 1 ошибка файла, "
               "2 ошибка аргументов, 3 ошибка данных.",
    )
    parser.add_argument("-i", "--input", required=True, type=Path,
                        help="входной файл .txt или .json")
    parser.add_argument("-o", "--output", type=Path,
                        help="файл результата (JSON)")
    parser.add_argument("-m", "--mode", required=True,
                        choices=("process", "analyze", "stats"),
                        help="режим работы")
    parser.add_argument("--min-value", type=finite_float,
                        help="оставить значения не меньше указанного")
    parser.add_argument("--max-value", type=finite_float,
                        help="оставить значения не больше указанного")
    parser.add_argument("--outlier-threshold", type=non_negative_float,
                        help="максимальное отклонение от медианы "
                             f"(в analyze по умолчанию {DEFAULT_THRESHOLD:g})")
    parser.add_argument("--normalize", choices=("minmax", "zscore"),
                        help="нормализовать значения после фильтров")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="подробный лог (DEBUG)")
    parser.add_argument("--version", action="version",
                        version=f"%(prog)s {__version__}")
    return parser


def build_pipeline(args: argparse.Namespace) -> DataPipeline:
    """Собирает конвейер из аргументов: диапазон, выбросы, нормализация."""
    transforms = []
    if args.min_value is not None or args.max_value is not None:
        transforms.append(
            create_range_filter(args.min_value, args.max_value)
        )
    threshold = args.outlier_threshold
    if threshold is None and args.mode == "analyze":
        threshold = DEFAULT_THRESHOLD
    if threshold is not None:
        transforms.append(create_outlier_filter(threshold))
    if args.normalize:
        transforms.append(create_normalizer(args.normalize))
    return DataPipeline(transforms)


def format_statistics(stats: dict[str, float]) -> str:
    """Форматирует показатели в таблицу для вывода."""
    return "\n".join(
        f"  {LABELS[key]:<18} {value:>12.6g}" for key, value in stats.items()
    )


def save_json(path: Path, payload: dict) -> None:
    """Сохраняет результат в JSON, создавая каталоги."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    logger.info("Результат сохранён: %s", path)


def run(args: argparse.Namespace) -> None:
    """Выполняет выбранный режим."""
    dataset = Dataset.from_file(args.input)
    logger.info("Загружено значений: %d", len(dataset))
    logger.debug("%s", dataset)

    source = dataset.values
    pipeline = build_pipeline(args)
    logger.debug("%s", pipeline)
    dataset(pipeline)
    payload = {"mode": args.mode, "input": args.input.name}

    if args.mode == "process":
        payload["values"] = dataset.values
        payload["statistics"] = dataset.statistics()
        print(f"Обработано: {len(source)} -> {len(dataset)}")
        print("Значения:", ", ".join(f"{x:g}" for x in dataset))
    elif args.mode == "analyze":
        # Убранные значения определяются до нормализации
        kept = DataPipeline(
            t for t in pipeline if not t.__name__.startswith("normalizer")
        ).process(source)
        remaining = list(kept)
        removed = []
        for value in source:
            if value in remaining:
                remaining.remove(value)
            else:
                removed.append(value)
        payload["removed"] = removed
        payload["before"] = Dataset(source).statistics()
        payload["after"] = dataset.statistics()
        print("До фильтрации:")
        print(format_statistics(payload["before"]))
        print("После обработки:")
        print(format_statistics(payload["after"]))
        print("Убрано:", ", ".join(f"{x:g}" for x in removed) or "ничего")
    else:
        payload["statistics"] = dataset.statistics()
        print(format_statistics(payload["statistics"]))

    output = args.output
    if output is None and args.mode == "process":
        output = DEFAULT_OUTPUT
    if output is not None:
        save_json(output, payload)


def main(argv: list[str] | None = None) -> int:
    """Разбирает аргументы, запускает режим и возвращает код выхода."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if (args.min_value is not None and args.max_value is not None
            and args.min_value > args.max_value):
        parser.error("--min-value не может быть больше --max-value")
    if args.output and args.output.resolve() == args.input.resolve():
        parser.error("--output не должен совпадать с --input")

    setup_logging(args.verbose, LOG_FILE)
    logger.info("Запуск в режиме %s", args.mode)
    try:
        run(args)
    except FileNotFoundError as error:
        logger.error("Файл не найден: %s", error.filename)
        return EXIT_FILE_ERROR
    except OSError as error:
        logger.error("Ошибка работы с файлом: %s", error)
        return EXIT_FILE_ERROR
    except StatsError as error:
        logger.error("%s", error)
        return EXIT_DATA_ERROR
    except OverflowError:
        logger.error("Значения слишком велики для расчёта")
        return EXIT_DATA_ERROR
    logger.info("Готово")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
