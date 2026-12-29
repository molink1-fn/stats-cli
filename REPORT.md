# Итоговый проект: stats-cli, калькулятор статистических показателей

> Разработка профессиональной консольной утилиты
> Курс «Программирование на Python»

## 1. Титульная часть

| Поле | Значение |
|---|---|
| Название проекта | `stats-cli`, калькулятор статистических показателей |
| Предметная область | Калькулятор статистических показателей (№ 3) |
| Автор | Санников Михаил |
| Группа | ИТ-1,2-2026 |
| Репозиторий | [вставьте ссылку на GitHub] |
| Дата сдачи | [дата] |
| Версия | 1.0.0 |

## 2. Описание предметной области

### 2.1. Что делает проект

Утилита читает числовой ряд из файла и считает среднее, медиану, дисперсию,
стандартное отклонение, минимум, максимум и размах. Перед расчётом можно
отфильтровать значения по диапазону, убрать выбросы и нормализовать ряд.
Она пригодится тем, кому нужно быстро обработать измерения, оценки или
другие числовые данные: выброс может сильно исказить среднее и дисперсию.

### 2.2. Какие данные обрабатываются

| Поле | Тип | Описание |
|---|---|---|
| значение | `float` | конечное число, один элемент ряда |

Формат входного файла: `.txt` или `.json`.

Обоснование: ряд не имеет вложенной структуры, поэтому достаточно
текстового файла с числами; JSON-список удобен для обмена с программами.

### 2.3. Пример входных данных

```
12.5
15.3
14.8
100.0
13.9
14.2
15.1
13.5
```

## 3. Архитектура проекта

### 3.1. Структура каталогов

```
stats-cli/
├── main.py
├── data/values.txt
├── src/statscli/
│   ├── __init__.py
│   ├── exceptions.py
│   ├── logger.py
│   ├── factories/filters.py
│   ├── decorators/tools.py
│   ├── analyzers/statistics.py, dataset.py
│   └── pipeline/processor.py
├── tests/
├── profiling/profile_timeit.py
├── examples/demo_usage.sh
└── .github/workflows/tests.yml
```

Поток данных:

```
файл → Dataset.from_file → DataPipeline (диапазон → выбросы → нормализация)
     → compute_statistics → консоль и JSON
```

### 3.2. Описание модулей

| Модуль | Назначение | Связь с ЛР |
|---|---|:---:|
| `factories/` | фабрики-замыкания фильтров и преобразований | ЛР 8 |
| `decorators/` | логирование, счётчик вызовов, повторы, замер времени | ЛР 8 |
| `analyzers/` | расчёт показателей и класс `Dataset` | ЛР 7, 9 |
| `pipeline/` | класс-конвейер `DataPipeline` | ЛР 8 |
| `logger.py` | настройка логирования | ЛР 11 |
| `main.py` | CLI | ЛР 10 |
| `tests/` | тесты pytest | ЛР 12 |

### 3.3. Реализованные компоненты

Фабрики-замыкания:
- `create_outlier_filter(threshold)`: убирает значения, далёкие от медианы;
- `create_range_filter(min_v, max_v)`: оставляет значения из отрезка;
- `create_normalizer(method)`: нормализация `minmax` или `zscore`;
- `create_pipeline(transforms)`: применяет преобразования слева направо.

Декораторы:
- `@log_calls`: логирование вызовов;
- `@count_calls`: подсчёт вызовов;
- `@retry`: повтор при временных ошибках чтения;
- `@measure_time` (новый): замер времени выполнения.

Класс-методы:
- `Dataset.from_file(path)`: ряд из `.txt` или `.json`;
- `Dataset.from_string(text)`: ряд из строки.

Магические методы: `__len__`, `__str__`, `__call__`, `__getitem__`,
`__iter__`.

### 3.4. Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|:---:|---|---|
| `--input` | `-i` | путь | входной файл |
| `--output` | `-o` | путь | выходной файл |
| `--mode` | `-m` | str | `process` / `analyze` / `stats` |
| `--verbose` | `-v` | флаг | подробный вывод |
| `--min-value` | | float | нижняя граница |
| `--max-value` | | float | верхняя граница |
| `--outlier-threshold` | | float | порог выбросов |
| `--normalize` | | str | `minmax` / `zscore` |

## 4. Результаты тестирования

### 4.1. Сводка тестов

| Показатель | Значение |
|---|:---:|
| Всего тестов | 90 |
| Пройдено | 90 |
| Провалено | 0 |
| Покрытие кода | [впишите TOTAL из п. 4.3] |

### 4.2. Вывод запуска тестов

```
============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-9.1.1, pluggy-1.6.0 -- /usr/local/bin/python3
rootdir: /home/claude/stats-cli
configfile: pyproject.toml
plugins: platformdirs-4.13.5, anyio-4.15.1
collecting ... collected 90 items

tests/test_analyzers.py::test_compute_statistics_values[count-8] PASSED  [  1%]
tests/test_analyzers.py::test_compute_statistics_values[min-2] PASSED    [  2%]
tests/test_analyzers.py::test_compute_statistics_values[max-9] PASSED    [  3%]
tests/test_analyzers.py::test_compute_statistics_values[mean-5] PASSED   [  4%]
tests/test_analyzers.py::test_compute_statistics_values[median-4.5] PASSED [  5%]
tests/test_analyzers.py::test_compute_statistics_values[variance-4] PASSED [  6%]
tests/test_analyzers.py::test_compute_statistics_values[std_dev-2] PASSED [  7%]
tests/test_analyzers.py::test_compute_statistics_values[range-7] PASSED  [  8%]
tests/test_analyzers.py::test_median_of_odd_count PASSED                 [ 10%]
tests/test_analyzers.py::test_from_string_skips_comments PASSED          [ 11%]
tests/test_analyzers.py::test_from_file_reads_text PASSED                [ 12%]
tests/test_analyzers.py::test_from_file_reads_json PASSED                [ 13%]
tests/test_analyzers.py::test_classmethods_respect_inheritance PASSED    [ 14%]
tests/test_analyzers.py::test_len_and_getitem PASSED                     [ 15%]
tests/test_analyzers.py::test_str_is_readable PASSED                     [ 16%]
tests/test_analyzers.py::test_call_applies_transform_and_records_history PASSED [ 17%]
tests/test_analyzers.py::test_values_property_returns_copy PASSED        [ 18%]
tests/test_analyzers.py::test_statistics_of_dataset PASSED               [ 20%]
tests/test_cli.py::test_modes_exit_successfully[process] PASSED          [ 21%]
tests/test_cli.py::test_modes_exit_successfully[analyze] PASSED          [ 22%]
tests/test_cli.py::test_modes_exit_successfully[stats] PASSED            [ 23%]
tests/test_cli.py::test_process_saves_filtered_values PASSED             [ 24%]
tests/test_cli.py::test_analyze_reports_removed_outlier PASSED           [ 25%]
tests/test_cli.py::test_stats_writes_requested_output PASSED             [ 26%]
tests/test_cli.py::test_missing_file_gives_code_1 PASSED                 [ 27%]
tests/test_cli.py::test_bad_data_gives_code_3 PASSED                     [ 28%]
tests/test_cli.py::test_nothing_left_after_filter_gives_code_3 PASSED    [ 30%]
tests/test_cli.py::test_huge_values_give_code_3 PASSED                   [ 31%]
tests/test_cli.py::test_bad_arguments_give_code_2[extra0] PASSED         [ 32%]
tests/test_cli.py::test_bad_arguments_give_code_2[extra1] PASSED         [ 33%]
tests/test_cli.py::test_bad_arguments_give_code_2[extra2] PASSED         [ 34%]
tests/test_cli.py::test_output_equal_to_input_is_rejected PASSED         [ 35%]
tests/test_cli.py::test_verbose_switches_level[False-20] PASSED          [ 36%]
tests/test_cli.py::test_verbose_switches_level[True-10] PASSED           [ 37%]
tests/test_cli.py::test_log_file_is_appended PASSED                      [ 38%]
tests/test_cli.py::test_unavailable_log_file_is_not_fatal PASSED         [ 40%]
tests/test_decorators.py::test_log_calls_logs_and_returns_result PASSED  [ 41%]
tests/test_decorators.py::test_count_calls_counters_are_independent PASSED [ 42%]
tests/test_decorators.py::test_retry_succeeds_after_failures PASSED      [ 43%]
tests/test_decorators.py::test_retry_raises_after_all_attempts PASSED    [ 44%]
tests/test_decorators.py::test_retry_rejects_zero_attempts PASSED        [ 45%]
tests/test_decorators.py::test_measure_time_stores_elapsed PASSED        [ 46%]
tests/test_decorators.py::test_decorators_preserve_metadata[log_calls] PASSED [ 47%]
tests/test_decorators.py::test_decorators_preserve_metadata[count_calls] PASSED [ 48%]
tests/test_decorators.py::test_decorators_preserve_metadata[measure_time] PASSED [ 50%]
tests/test_decorators.py::test_decorators_preserve_metadata[decorator] PASSED [ 51%]
tests/test_decorators.py::test_log_calls_shortens_long_arguments PASSED  [ 52%]
tests/test_edge_cases.py::test_empty_input_raises[] PASSED               [ 53%]
tests/test_edge_cases.py::test_empty_input_raises[   \n] PASSED          [ 54%]
tests/test_edge_cases.py::test_empty_input_raises[# \u0442\u043e\u043b\u044c\u043a\u043e \u043a\u043e\u043c\u043c\u0435\u043d\u0442\u0430\u0440\u0438\u0439] PASSED [ 55%]
tests/test_edge_cases.py::test_invalid_number_raises[abc] PASSED         [ 56%]
tests/test_edge_cases.py::test_invalid_number_raises[1,5] PASSED         [ 57%]
tests/test_edge_cases.py::test_invalid_number_raises[nan] PASSED         [ 58%]
tests/test_edge_cases.py::test_invalid_number_raises[inf] PASSED         [ 60%]
tests/test_edge_cases.py::test_bad_json_raises[{broken-DataFormatError] PASSED [ 61%]
tests/test_edge_cases.py::test_bad_json_raises[{"a": 1}-DataFormatError] PASSED [ 62%]
tests/test_edge_cases.py::test_bad_json_raises[[true]-DataFormatError] PASSED [ 63%]
tests/test_edge_cases.py::test_bad_json_raises[["x"]-DataFormatError] PASSED [ 64%]
tests/test_edge_cases.py::test_bad_json_raises[[]-EmptyDataError] PASSED [ 65%]
tests/test_edge_cases.py::test_non_utf8_file_raises PASSED               [ 66%]
tests/test_edge_cases.py::test_missing_file_raises PASSED                [ 67%]
tests/test_edge_cases.py::test_statistics_of_empty_data_raises PASSED    [ 68%]
tests/test_edge_cases.py::test_single_value_statistics PASSED            [ 70%]
tests/test_edge_cases.py::test_normalizing_equal_values_avoids_division_by_zero[minmax] PASSED [ 71%]
tests/test_edge_cases.py::test_normalizing_equal_values_avoids_division_by_zero[zscore] PASSED [ 72%]
tests/test_edge_cases.py::test_boundary_values_pass_range_filter PASSED  [ 73%]
tests/test_edge_cases.py::test_value_exactly_at_threshold_is_kept PASSED [ 74%]
tests/test_factories.py::test_outlier_filter_removes_outlier PASSED      [ 75%]
tests/test_factories.py::test_outlier_filter_does_not_mutate_input PASSED [ 76%]
tests/test_factories.py::test_range_filter_keeps_values_inside_bounds[2-4-expected0] PASSED [ 77%]
tests/test_factories.py::test_range_filter_keeps_values_inside_bounds[None-2-expected1] PASSED [ 78%]
tests/test_factories.py::test_range_filter_keeps_values_inside_bounds[4-None-expected2] PASSED [ 80%]
tests/test_factories.py::test_range_filter_keeps_values_inside_bounds[10-20-expected3] PASSED [ 81%]
tests/test_factories.py::test_range_filters_are_independent PASSED       [ 82%]
tests/test_factories.py::test_normalizer_scales_values[minmax-expected0] PASSED [ 83%]
tests/test_factories.py::test_normalizer_scales_values[zscore-expected1] PASSED [ 84%]
tests/test_factories.py::test_transforms_return_empty_for_empty_input[outlier_filter(1)] PASSED [ 85%]
tests/test_factories.py::test_transforms_return_empty_for_empty_input[range_filter(0, 1)] PASSED [ 86%]
tests/test_factories.py::test_transforms_return_empty_for_empty_input[normalizer(minmax)] PASSED [ 87%]
tests/test_factories.py::test_pipeline_applies_left_to_right PASSED      [ 88%]
tests/test_factories.py::test_factories_reject_bad_parameters[create_outlier_filter-args0] PASSED [ 90%]
tests/test_factories.py::test_factories_reject_bad_parameters[create_range_filter-args1] PASSED [ 91%]
tests/test_factories.py::test_factories_reject_bad_parameters[create_normalizer-args2] PASSED [ 92%]
tests/test_pipeline.py::test_process_applies_all_steps PASSED            [ 93%]
tests/test_pipeline.py::test_process_does_not_mutate_input PASSED        [ 94%]
tests/test_pipeline.py::test_len_returns_number_of_steps PASSED          [ 95%]
tests/test_pipeline.py::test_iter_returns_transforms PASSED              [ 96%]
tests/test_pipeline.py::test_str_lists_steps PASSED                      [ 97%]
tests/test_pipeline.py::test_empty_pipeline_returns_same_values PASSED   [ 98%]
tests/test_pipeline.py::test_removed_keeps_order_and_duplicates PASSED   [100%]

============================== 90 passed in 0.13s ==============================
```

### 4.3. Отчёт о покрытии кода

```
[вставьте вывод команд:
coverage run -m pytest tests/
coverage report]
```

Модули с наименьшим покрытием: [укажите по отчёту и объясните почему].

### 4.4. Что покрывают тесты

Число тестов считается с учётом параметризации.

| Модуль | Тестов | Что проверяется |
|---|:---:|---|
| Фабрики | 16 | фильтрация, пустой ввод, независимость, порядок |
| Декораторы | 11 | логирование, счётчики, повторы, метаданные |
| Dataset и статистики | 18 | значения, класс-методы, магические методы |
| Конвейер | 7 | порядок шагов, итерация, убранные значения |
| Граничные случаи | 20 | пустой ввод, плохой файл, деление на ноль |
| CLI и логи | 18 | режимы, коды выхода, `--verbose`, лог-файл |

## 5. Результаты профилирования

Замеры сделаны на файле из 200 000 значений (команда для создания есть в
README). Абсолютные числа зависят от компьютера.

### 5.1. Профилирование через `cProfile`

```
python -m cProfile -s cumulative main.py -i data/output.big.txt --mode analyze
```

Топ-5 функций по собственному времени до оптимизации (всего 4,1 с):

| Функция | Вызовов | Время (сек) |
|---|:---:|:---:|
| `list.remove` | 200 071 | 3.153 |
| `sorted` | 7 | 0.131 |
| `Dataset.from_string` | 1 | 0.129 |
| `math.fsum` | 10 | 0.123 |
| генератор в `variance` | 800 004 | 0.106 |

После оптимизации (всего 0,9 с):

| Функция | Вызовов | Время (сек) |
|---|:---:|:---:|
| `sorted` | 7 | 0.135 |
| `Dataset.from_string` | 1 | 0.132 |
| `math.fsum` | 10 | 0.123 |
| генератор в `variance` | 800 004 | 0.107 |
| `_to_number` | 200 000 | 0.089 |

### 5.2. Профилирование через `timeit`

```
1000 вызовов на 1000 значений
  range_filter           0.0542 с     0.0542 мс/вызов
  outlier_filter         0.1089 с     0.1089 мс/вызов
  normalizer(minmax)     0.0595 с     0.0595 мс/вызов
  normalizer(zscore)     0.1405 с     0.1405 мс/вызов
  compute_statistics     0.3160 с     0.3160 мс/вызов
Поиск отброшенных значений, 3 вызова
  n=1000    было   0.0004 с   стало   0.0004 с
  n=10000   было   0.0321 с   стало   0.0036 с
  n=100000  было   3.5171 с   стало   0.0469 с
```

### 5.3. Сравнение режимов работы

Медиана 7 запусков без cProfile, 200 000 значений.

| Режим | До оптимизации (с) | После (с) |
|---|:---:|:---:|
| `process` | 0.314 | 0.276 |
| `analyze` | 3.559 | 0.42 |
| `stats` | 0.245 | 0.216 |

Заметное ускорение есть только в `analyze`; разница в остальных режимах
небольшая.

### 5.4. Узкое место и оптимизация

Узкое место: в режиме `analyze` убранные значения искались через
`list.remove`, то есть линейный поиск выполнялся для каждого элемента
(сложность O(n·m)).

Сделано: остаток считается в `collections.Counter`, поиск стал O(n).
Заодно `@log_calls` перестал строить строки при выключенном DEBUG и
сокращает длинные аргументы через `reprlib`.

Что ещё можно улучшить: `compute_statistics` считает среднее и дисперсию
повторно (внутри `std_dev`) и сортирует ряд для медианы; промежуточные
результаты можно переиспользовать.

## 6. Выводы

### 6.1. Что удалось

- Реализованы фабрики, четыре декоратора, два класс-метода и конвейер.
- CLI с тремя режимами, понятными ошибками и кодами выхода.
- 90 тестов, все проходят.
- Режим `analyze` на большом файле ускорен примерно в 8 раз.

### 6.2. Возникшие трудности

- `Dataset.__call__` ожидал у преобразования атрибут `__name__`, и передача
  объекта конвейера приводила к `AttributeError`; исправлено.
- Фабрики используют статистики, а `Dataset` использует фабрики: чтобы не
  было циклического импорта, `Dataset` не реэкспортируется из `analyzers`.

### 6.3. Что можно улучшить

- Читать большие файлы построчно.
- Добавить чтение CSV с выбором столбца.
- Добавить квартили и фильтр выбросов по межквартильному размаху.

## Приложение А. Примеры запуска

```
python main.py -i data/values.txt --mode process --min-value 10 --max-value 20
python main.py -i data/values.txt --mode analyze --outlier-threshold 50
python main.py -i data/values.txt --mode stats
python main.py -i data/values.txt --mode process --normalize minmax -v
```

## Приложение Б. Пример содержимого `data/app.log`

```
[2026-12-27 23:00:28] [INFO] Запуск в режиме process
[2026-12-27 23:00:28] [INFO] Загружено значений: 8
[2026-12-27 23:00:28] [INFO] Результат сохранён: data/output.json
[2026-12-27 23:00:28] [DEBUG] DataPipeline: outlier_filter(50.0)
[2026-12-27 23:00:28] [DEBUG] [outlier_filter(50.0)] было: 8, осталось: 7
[2026-12-27 23:00:28] [DEBUG] [outlier_filter(50.0)] было: 8, осталось: 7
[2026-12-27 23:00:28] [INFO] Готово
[2026-12-27 23:00:28] [ERROR] Файл не найден: data/nofile.txt
```

## Приложение В. История коммитов

```
*   2467c33 merge: feature/presentation Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
|\  
| * 8568541 docs: add presentation slides Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
|/  
*   32b2a05 merge: feature/docs Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
|\  
| * e86cdf5 docs: add README, report, demo script and CI workflow Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
|/  
*   01d98fc merge: feature/optimization Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
|\  
| * 392fd85 perf: find removed values in O(n) and shorten debug logging Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
|/  
*   5db6182 merge: feature/tests Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
|\  
| * 551942a test: add unit, edge case and CLI tests Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
|/  
* 9886ae6 fix: allow applying a pipeline object to Dataset Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
*   0097565 merge: feature/cli Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
|\  
| * 3d85de7 feat: add CLI with process, analyze and stats modes Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
| * 8fd9e25 feat: add console and file logging Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
|/  
*   256ac96 merge: feature/core Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
|\  
| * ebc98dd feat: add filter factories, Dataset and pipeline Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
| * cef8eed feat: add logging, counting, retry and timing decorators Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01CzbzYgXApLkDZn8V8AcJUh
|/  
* 09c78f5 chore: initialize project structure
```
