"""Интеграционные тесты командной строки и логирования."""

import json
import logging

import pytest

import main
from statscli.logger import setup_logging


@pytest.fixture(autouse=True)
def isolated_paths(tmp_path, monkeypatch):
    """Направляет лог и вывод по умолчанию во временный каталог."""
    monkeypatch.setattr(main, "LOG_FILE", tmp_path / "app.log")
    monkeypatch.setattr(main, "DEFAULT_OUTPUT", tmp_path / "output.json")


def run_cli(path, mode, *extra):
    """Запускает CLI и возвращает код выхода."""
    return main.main(["-i", str(path), "-m", mode, *extra])


@pytest.mark.parametrize("mode", ["process", "analyze", "stats"])
def test_modes_exit_successfully(values_file, mode):
    assert run_cli(values_file, mode) == 0


def test_process_saves_filtered_values(values_file, tmp_path):
    run_cli(values_file, "process", "--min-value", "10", "--max-value", "20")
    saved = json.loads((tmp_path / "output.json").read_text("utf-8"))
    assert saved["statistics"]["count"] == 7


def test_analyze_reports_removed_outlier(values_file, capsys):
    run_cli(values_file, "analyze", "--normalize", "minmax")
    assert "Убрано: 100" in capsys.readouterr().out


def test_stats_writes_requested_output(values_file, tmp_path):
    target = tmp_path / "out" / "stats.json"
    run_cli(values_file, "stats", "-o", str(target))
    assert target.exists()


def test_missing_file_gives_code_1(tmp_path):
    assert run_cli(tmp_path / "no.txt", "stats") == 1


def test_bad_data_gives_code_3(tmp_path):
    path = tmp_path / "bad.txt"
    path.write_text("abc", encoding="utf-8")
    assert run_cli(path, "stats") == 3


def test_nothing_left_after_filter_gives_code_3(values_file):
    assert run_cli(values_file, "stats", "--min-value", "1000") == 3


def test_huge_values_give_code_3(tmp_path):
    path = tmp_path / "huge.txt"
    path.write_text("1e308 -1e308", encoding="utf-8")
    assert run_cli(path, "stats") == 3


@pytest.mark.parametrize("extra", [
    ["--min-value", "5", "--max-value", "1"],
    ["--outlier-threshold", "-1"],
    ["--min-value", "nan"],
])
def test_bad_arguments_give_code_2(values_file, extra):
    with pytest.raises(SystemExit) as error:
        run_cli(values_file, "stats", *extra)
    assert error.value.code == 2


def test_output_equal_to_input_is_rejected(values_file):
    with pytest.raises(SystemExit):
        run_cli(values_file, "process", "-o", str(values_file))


@pytest.mark.parametrize("verbose, level", [
    (False, logging.INFO),
    (True, logging.DEBUG),
])
def test_verbose_switches_level(verbose, level):
    assert setup_logging(verbose).level == level


def test_log_file_is_appended(tmp_path):
    path = tmp_path / "log.txt"
    for message in ("первый", "второй"):
        setup_logging(log_file=path).info(message)
    text = path.read_text("utf-8")
    assert "первый" in text and "второй" in text


def test_unavailable_log_file_is_not_fatal(tmp_path):
    logger = setup_logging(log_file=tmp_path)
    assert len(logger.handlers) == 1
