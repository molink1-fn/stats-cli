"""Тесты декораторов."""

import logging

import pytest

from statscli.decorators import count_calls, log_calls, measure_time, retry


def test_log_calls_logs_and_returns_result(caplog):
    @log_calls
    def add(a, b):
        return a + b

    with caplog.at_level(logging.DEBUG, logger="statscli"):
        assert add(2, 3) == 5
    assert "Вызов add" in caplog.text


def test_count_calls_counters_are_independent():
    @count_calls
    def first():
        return None

    @count_calls
    def second():
        return None

    first()
    first()
    second()
    assert (first.call_count, second.call_count) == (2, 1)


def test_retry_succeeds_after_failures():
    attempts = []

    @retry(times=3)
    def unstable():
        attempts.append(1)
        if len(attempts) < 3:
            raise ValueError("сбой")
        return "ok"

    assert unstable() == "ok"


def test_retry_raises_after_all_attempts():
    attempts = []

    @retry(times=2)
    def broken():
        attempts.append(1)
        raise ValueError("сбой")

    with pytest.raises(ValueError):
        broken()
    assert len(attempts) == 2


def test_retry_rejects_zero_attempts():
    with pytest.raises(ValueError):
        retry(times=0)


def test_measure_time_stores_elapsed():
    @measure_time
    def work():
        return 1

    work()
    assert work.last_elapsed >= 0


@pytest.mark.parametrize("decorator", [
    log_calls, count_calls, measure_time, retry(),
])
def test_decorators_preserve_metadata(decorator):
    def sample():
        """Описание."""

    wrapped = decorator(sample)
    assert (wrapped.__name__, wrapped.__doc__) == ("sample", "Описание.")


def test_log_calls_shortens_long_arguments(caplog):
    @log_calls
    def size(data):
        return len(data)

    with caplog.at_level(logging.DEBUG, logger="statscli"):
        size(list(range(10_000)))
    assert max(len(r.getMessage()) for r in caplog.records) < 200
