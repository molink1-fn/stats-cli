"""Общие фикстуры."""

import logging

import pytest

SAMPLE = [12.5, 15.3, 14.8, 100.0, 13.9, 14.2, 15.1, 13.5]


@pytest.fixture
def values():
    """Свежая копия примера из задания (100.0 является выбросом)."""
    return list(SAMPLE)


@pytest.fixture
def values_file(tmp_path, values):
    """Временный файл с примером данных."""
    path = tmp_path / "values.txt"
    path.write_text("\n".join(map(str, values)), encoding="utf-8")
    return path


@pytest.fixture(autouse=True)
def reset_logging():
    """Закрывает обработчики логгера после каждого теста."""
    yield
    logger = logging.getLogger("statscli")
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()
    logger.setLevel(logging.NOTSET)
