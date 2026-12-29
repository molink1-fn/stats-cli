# stats-cli: калькулятор статистических показателей

Консольная утилита для анализа числовых рядов: среднее, медиана, дисперсия,
стандартное отклонение, минимум, максимум и размах. Перед расчётом можно
отфильтровать значения по диапазону, убрать выбросы и нормализовать ряд.

- Автор: Санников Михаил
- Группа: ИТ-1,2-2026
- Репозиторий: https://github.com/molink1-fn/stats-cli
- Лицензия: MIT

## Установка

Нужен Python 3.10 или новее. Сама утилита использует только стандартную
библиотеку.

```bash
pip install -r requirements.txt   # pytest и coverage для тестов
pip install -e .                  # по желанию: пакет statscli
```

## Примеры запуска

```bash
python main.py -i data/values.txt --mode process --min-value 10 --max-value 20
python main.py -i data/values.txt --mode analyze --outlier-threshold 50
python main.py -i data/values.txt --mode stats
python main.py -i data/values.txt --mode process --normalize minmax -v
python main.py -i data/values.txt --mode stats -o data/output.json
python main.py --help
```

## Формат входного файла

`.txt` (UTF-8): числа через пробел или с новой строки, разделитель дробной
части точка, всё после `#` считается комментарием.

```
12.5
15.3
14.8
100.0   # выброс
13.9
14.2
15.1
13.5
```

`.json`: список чисел, например `[12.5, 15.3, 14.8]`.

## Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|:---:|---|---|
| `--input` | `-i` | путь | входной файл (обязательный) |
| `--mode` | `-m` | `process`/`analyze`/`stats` | режим (обязательный) |
| `--output` | `-o` | путь | файл результата JSON |
| `--min-value` | | число | оставить значения не меньше |
| `--max-value` | | число | оставить значения не больше |
| `--outlier-threshold` | | число ≥ 0 | максимальное отклонение от медианы |
| `--normalize` | | `minmax`/`zscore` | нормализация после фильтров |
| `--verbose` | `-v` | флаг | уровень DEBUG вместо INFO |
| `--version` | | флаг | версия программы |
| `--help` | `-h` | флаг | справка |

## Режимы

| Режим | Что делает |
|---|---|
| `process` | фильтрует и преобразует ряд, печатает и сохраняет его (по умолчанию в `data/output.json`) |
| `analyze` | сравнивает показатели до и после фильтров и показывает убранные значения; порог выбросов по умолчанию 50 |
| `stats` | печатает показатели ряда (после фильтров, если они заданы) |

Выброс: значение, у которого `|x - медиана| > threshold`. Дисперсия и
стандартное отклонение считаются для генеральной совокупности.

## Коды выхода

| Код | Значение |
|:---:|---|
| 0 | успех |
| 1 | файл не найден или ошибка чтения/записи |
| 2 | неверные аргументы |
| 3 | неверные данные или после фильтров ничего не осталось |

## Структура проекта

```
stats-cli/
├── main.py                  # CLI
├── src/statscli/
│   ├── factories/filters.py     # фабрики-замыкания
│   ├── decorators/tools.py      # декораторы
│   ├── analyzers/statistics.py  # расчёт показателей
│   ├── analyzers/dataset.py     # класс Dataset
│   ├── pipeline/processor.py    # класс DataPipeline
│   ├── exceptions.py
│   └── logger.py
├── tests/                   # pytest
├── profiling/               # замеры timeit
├── data/values.txt          # пример данных
├── examples/demo_usage.sh
├── README.md, REPORT.md, LICENSE, requirements.txt, pyproject.toml
```

Лог пишется в консоль (stderr) и дописывается в `data/app.log`.

## Тестирование

```bash
pytest tests/ -v
```

## Покрытие кода

```bash
coverage run -m pytest tests/ -v
coverage report
coverage html      # подробный отчёт в htmlcov/index.html
```

GitHub Actions выполняет эти команды при каждом push и проверяет, что
покрытие не ниже 75%.

## Профилирование

```bash
python -c "import random; random.seed(1); open('data/output.big.txt','w').write('\n'.join(f'{random.gauss(50,10):.3f}' for _ in range(200000)))"
python -m cProfile -s cumulative main.py -i data/output.big.txt --mode analyze
python profiling/profile_timeit.py
```
