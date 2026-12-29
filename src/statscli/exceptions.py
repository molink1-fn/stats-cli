"""Исключения пакета statscli."""


class StatsError(Exception):
    """Базовая ошибка калькулятора."""


class DataFormatError(StatsError):
    """Входные данные имеют неверный формат."""


class EmptyDataError(StatsError):
    """Для расчёта не осталось ни одного значения."""
