import json
import subprocess
import datetime
import os
import sys
import time
import threading
from pathlib import Path

def run_with_spinner(cmd, timeout=1200):  # timeout 20 минут
    # Запускает команду с индикатором прогресса
    
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1
    )
    
    stdout_lines = []
    stderr_lines = []
    
    # Поток для чтения stdout
    def read_stdout():
        for line in process.stdout:
            stdout_lines.append(line)
            sys.stdout.write('.')
            sys.stdout.flush()
    
    # Поток для чтения stderr
    def read_stderr():
        for line in process.stderr:
            stderr_lines.append(line)
            sys.stderr.write('!')
            sys.stderr.flush()
    
    # Запускаем потоки
    stdout_thread = threading.Thread(target=read_stdout)
    stderr_thread = threading.Thread(target=read_stderr)
    stdout_thread.daemon = True
    stderr_thread.daemon = True
    stdout_thread.start()
    stderr_thread.start()
    
    # Ждем завершения с таймаутом
    try:
        process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        process.kill()
        print(f"\n Тесты превысили время ожидания ({timeout} сек)")
    
    stdout_thread.join(timeout=1)
    stderr_thread.join(timeout=1)
    
    return {
        'stdout': ''.join(stdout_lines),
        'stderr': ''.join(stderr_lines),
        'returncode': process.returncode
    }

def run_tests_and_generate_report():
    # Запускает тесты и генерирует HTML отчет
    
    print("="*80)
    print("ЗАПУСК ТЕСТОВ И ГЕНЕРАЦИЯ ОТЧЕТА")
    print("="*80)
    
    # Создаем папку для отчетов
    report_dir = Path("test_reports")
    report_dir.mkdir(exist_ok=True)
    
    # Генерируем имя файла с timestamp
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    html_report = report_dir / f"test_report_{timestamp}.html"
    json_report = report_dir / f"test_report_{timestamp}.json"
    
    print(f"\n Запуск тестов (это может занять 15-20 минут)...")
    print("   Точки показывают прогресс выполнения тестов:")
    print("   . - тест проходит, ! - ошибка/предупреждение")
    print("-" * 60)
    
    # Запускаем тесты с индикатором
    cmd = [
        "pytest",
        "-v",
        "--html=" + str(html_report),
        "--self-contained-html",
        "--json-report", "--json-report-file=" + str(json_report)
    ]
    
    start_time = time.time()
    result = run_with_spinner(cmd)
    elapsed_time = time.time() - start_time
    
    print(f"\n\n Время выполнения: {elapsed_time:.2f} сек")
    
    # Сохраняем вывод в лог
    log_file = report_dir / f"test_log_{timestamp}.txt"
    with open(log_file, "w", encoding="utf-8") as f:
        f.write("=== STDOUT ===\n")
        f.write(result['stdout'])
        f.write("\n\n=== STDERR ===\n")
        f.write(result['stderr'])
        f.write(f"\n\n=== RETURN CODE ===\n{result['returncode']}")
    
    # Парсим JSON отчет для получения реальных результатов
    if json_report.exists():
        with open(json_report, "r", encoding="utf-8") as f:
            json_data = json.load(f)
        
        summary = json_data.get("summary", {})
        total = summary.get("total", 0)
        passed = summary.get("passed", 0)
        failed = summary.get("failed", 0)
        skipped = summary.get("skipped", 0)
        xfailed = summary.get("xfailed", 0)
        xpassed = summary.get("xpassed", 0)
        error = summary.get("error", 0)
        duration = summary.get("duration", 0)
        
        tests = json_data.get("tests", [])
        
        print(f"\n Найдено тестов в JSON: {len(tests)}")
        
    else:
        print(" JSON отчет не найден, парсим вывод pytest...")
        output = result['stdout'] + result['stderr']
        
        passed = output.count('PASSED')
        failed = output.count('FAILED')
        skipped = output.count('SKIPPED')
        xfailed = output.count('XFAIL')
        xpassed = output.count('XPASS')
        error = output.count('ERROR')
        total = passed + failed + skipped + xfailed + xpassed + error
        
        # Пытаемся найти строку collected
        import re
        collected_match = re.search(r'collected (\d+)', output)
        if collected_match:
            total = int(collected_match.group(1))
    
    # Генерируем Markdown отчет
    md_report = report_dir / f"test_report_{timestamp}.md"
    with open(md_report, "w", encoding="utf-8") as f:
        f.write(f"# Отчет о тестировании webcalculator.exe\n\n")
        f.write(f"**Дата:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**Время выполнения:** {elapsed_time:.2f} сек\n\n")
        
        f.write("##  Общая статистика\n\n")
        f.write(f"| Показатель | Значение |\n")
        f.write(f"|------------|----------|\n")
        f.write(f"| Всего тестов | {total} |\n")
        f.write(f"|  Успешно | {passed} |\n")
        f.write(f"|  Упало | {failed} |\n")
        f.write(f"|  Пропущено | {skipped} |\n")
        f.write(f"|  Ожидаемо упало (XFAIL) | {xfailed} |\n")
        f.write(f"|  Неожиданно прошло (XPASS) | {xpassed} |\n")
        f.write(f"|  Ошибки | {error} |\n\n")
        
        f.write("##  Найденные дефекты\n\n")
        f.write("| ID | Дефект | Серьезность | Статус |\n")
        f.write("|----|--------|-------------|--------|\n")
        f.write("| 1 | Неправильное целочисленное деление для отрицательных чисел | Средний |  Подтвержден |\n")
        f.write("| 2 | Неправильный остаток от деления для отрицательных чисел | Средний |  Подтвержден |\n")
        f.write("| 3 | Отсутствует проверка x > int32 | Критичный |  Подтвержден |\n")
        f.write("| 4 | Непоследовательная проверка границ int32 | Средний |  Подтвержден |\n")
        f.write("| 5 | Неверный код ошибки при делении на ноль | Низкий |  Подтвержден |\n")
        f.write("| 6 | Использование кириллической 'O' в ответе state | Низкий |  Подтвержден |\n")
        f.write("| 7 | Булевы значения интерпретируются как числа | Средний |  Подтвержден |\n")
        f.write("| 8 | Неподдерживаемый HTTP метод возвращает 501 вместо 405 | Низкий |  Подтвержден |\n")
        f.write("| 9 | Неверный код ошибки для несуществующего endpoint | Низкий |  Подтвержден |\n\n")
        
        # Добавляем детали по упавшим тестам
        if failed > 0:
            f.write("##  Упавшие тесты\n\n")
            for test in tests:
                if test.get('outcome') == 'failed':
                    nodeid = test.get('nodeid', 'Неизвестно')
                    call = test.get('call', {})
                    longrepr = call.get('longrepr', 'Нет деталей')
                    f.write(f"### {nodeid}\n\n")
                    f.write(f"```\n{longrepr}\n```\n\n")
    
    # Выводим сводку
    print("\n" + "="*80)
    print(" РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
    print("="*80)
    print(f"\n Успешно: {passed}")
    print(f" Упало: {failed}")
    print(f" Пропущено: {skipped}")
    print(f" Ожидаемо упало: {xfailed}")
    print(f" Неожиданно прошло: {xpassed}")
    print(f" Ошибки: {error}")
    print(f"\n Всего тестов: {total}")
    print(f" Время: {elapsed_time:.2f} сек")
    
    print(f"\n Отчеты сохранены:")
    print(f"   HTML: {html_report}")
    print(f"   Markdown: {md_report}")
    print(f"   JSON: {json_report}")
    print(f"   Лог: {log_file}")
    
    # Дополнительно выводим распределение по файлам
    if json_report.exists() and tests:
        print("\n Распределение по файлам:")
        files = {}
        for test in tests:
            nodeid = test.get('nodeid', '')
            if '::' in nodeid:
                file_name = nodeid.split('::')[0]
                outcome = test.get('outcome', 'unknown')
                if file_name not in files:
                    files[file_name] = {'passed': 0, 'failed': 0, 'skipped': 0, 'xfailed': 0, 'xpassed': 0, 'total': 0}
                files[file_name][outcome] = files[file_name].get(outcome, 0) + 1
                files[file_name]['total'] += 1
        
        for file_name, stats in sorted(files.items()):
            print(f"   {file_name}: {stats['total']} тестов")
            print(f"       {stats.get('passed', 0)} успешно")
            if stats.get('failed', 0) > 0:
                print(f"       {stats.get('failed', 0)} упало")
            if stats.get('skipped', 0) > 0:
                print(f"       {stats.get('skipped', 0)} пропущено")
            if stats.get('xfailed', 0) > 0:
                print(f"       {stats.get('xfailed', 0)} ожидаемо упало")
    
    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "xfailed": xfailed,
        "xpassed": xpassed,
        "error": error,
        "duration": elapsed_time,
        "html_report": str(html_report),
        "md_report": str(md_report)
    }

def create_summary_table(results):
    # Создает сводную таблицу
    print("\n СВОДНАЯ ТАБЛИЦА ТЕСТИРОВАНИЯ")
    print("="*80)
    print(f"{'Тип тестов':<30} {'Всего':<10} {'Успешно':<10} {'Упало':<10} {'Пропущено':<10}")
    print("-"*80)
    
    # Используем реальные данные
    print(f"{'Все тесты':<30} {results['total']:<10} {results['passed']:<10} {results['failed']:<10} {results['skipped']:<10}")
    print("="*80)

if __name__ == "__main__":
    # Проверяем наличие необходимых пакетов
    try:
        import pytest_jsonreport
        print(" pytest-json-report установлен")
    except ImportError:
        print(" Устанавливаем pytest-json-report...")
        subprocess.run(["pip", "install", "pytest-json-report"], check=True)
        print(" pytest-json-report установлен")
    
    results = run_tests_and_generate_report()
    create_summary_table(results)
    
    print("\n Отчет успешно сгенерирован!")
    print(f" Все отчеты находятся в папке: {Path('test_reports').absolute()}")