"""Декораторы: логирование, подсчёт вызовов, повторы и замер времени."""

import functools
import logging
import time
from collections.abc import Callable

logger = logging.getLogger(__name__)


def log_calls(func: Callable) -> Callable:
    """Записывает в лог аргументы и результат каждого вызова."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.debug(f"Вызов {func.__name__}: args={args} kwargs={kwargs}")
        result = func(*args, **kwargs)
        logger.debug(f"Результат {func.__name__}: {result}")
        return result

    return wrapper


def count_calls(func: Callable) -> Callable:
    """Считает вызовы функции в атрибуте ``call_count``."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)

    wrapper.call_count = 0
    return wrapper


def retry(
    times: int = 3,
    exceptions: tuple[type[BaseException], ...] = (Exception,),
) -> Callable:
    """Повторяет вызов до ``times`` раз при указанных исключениях."""
    if times < 1:
        raise ValueError("times должен быть не меньше 1")

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as error:
                    logger.warning(
                        "%s: попытка %d из %d не удалась: %s",
                        func.__name__, attempt, times, error,
                    )
                    if attempt == times:
                        raise

        return wrapper

    return decorator


def measure_time(func: Callable) -> Callable:
    """Замеряет время выполнения и сохраняет его в ``last_elapsed``."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            wrapper.last_elapsed = time.perf_counter() - start
            logger.debug(
                "%s выполнена за %.3f мс",
                func.__name__, wrapper.last_elapsed * 1000,
            )

    wrapper.last_elapsed = None
    return wrapper
