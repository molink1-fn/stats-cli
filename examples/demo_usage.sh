#!/usr/bin/env bash
# Демонстрация всех режимов. Запуск: bash examples/demo_usage.sh
set -e
cd "$(dirname "$0")/.."

python main.py --help
python main.py -i data/values.txt --mode process --min-value 10 --max-value 20
python main.py -i data/values.txt --mode analyze --outlier-threshold 50
python main.py -i data/values.txt --mode stats
python main.py -i data/values.txt --mode process --normalize minmax -v
