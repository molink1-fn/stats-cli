"""Настройка логирования: консоль и файл."""

import logging
import sys
from pathlib import Path

LOG_FORMAT = "[%(asctime)s] [%(levelname)s] %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging(
    verbose: bool = False, log_file: str | Path | None = None
) -> logging.Logger:
    """Настраивает логгер пакета и возвращает его.

    ``verbose`` включает уровень DEBUG вместо INFO. Файл открывается на
    дозапись. Повторный вызов заменяет старые обработчики.
    """
    logger = logging.getLogger("statscli")
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)

    formatter = logging.Formatter(LOG_FORMAT, DATE_FORMAT)
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stderr)]
    file_error = None
    if log_file is not None:
        try:
            Path(log_file).parent.mkdir(parents=True, exist_ok=True)
            handlers.append(
                logging.FileHandler(log_file, mode="a", encoding="utf-8")
            )
        except OSError as error:
            file_error = error

    for handler in handlers:
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    if file_error:
        logger.warning("Лог-файл недоступен: %s", file_error)
    return logger
