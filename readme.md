# Автотесты для webcalculator.exe

##  Описание
Набор автоматических тестов для проверки приложения webcalculator.exe

##  Установка

# Создать виртуальное окружение
python -m venv venv
venv\Scripts\activate

# Установить зависимости
pip install pytest pytest-html pytest-metadata requests

# Перенести webcalculator.exe в /app/

## Запуск

# Запуск тестов
pytest --html=report.html --self-contained-html --json-report

# Запуск тестов + создание отчета
python generate_report.py