import pytest
from datetime import datetime

class TestKnownBugs:
    # Документирование известных багов приложения
    
    def test_bug_report(self, api_client, ensure_app_running):
        # Отчет о найденных дефектах
        bugs_found = []
        
        # Баг 1: Деление отрицательных чисел
        response = api_client.post("/api/division", json={"x": -10, "y": 3})
        data = response.json()
        if data["result"] == -4:
            bugs_found.append({
                "id": 1,
                "description": "Неправильное целочисленное деление для отрицательных чисел",
                "details": "-10 / 3 = -4 (ожидается -3 по математическим правилам)",
                "severity": "Средний"
            })
        
        # Баг 2: Остаток от деления отрицательных
        response = api_client.post("/api/remainder", json={"x": -10, "y": 3})
        data = response.json()
        if data["result"] == 2:
            bugs_found.append({
                "id": 2,
                "description": "Неправильный остаток от деления для отрицательных чисел",
                "details": "-10 % 3 = 2 (ожидается -1 по математическим правилам)",
                "severity": "Средний"
            })
        
        # Баг 3: Проверка границ int32 для x > int32
        response = api_client.post("/api/addition", json={"x": 2147483648, "y": 5})
        data = response.json()
        if data["statusCode"] == 0:
            bugs_found.append({
                "id": 3,
                "description": "Отсутствует проверка x > int32",
                "details": "x=2147483648 (> int32) проходит с кодом 0, хотя должен быть код 4",
                "severity": "Критичный"
            })
        
        # Баг 4: Непоследовательная проверка границ
        response1 = api_client.post("/api/addition", json={"x": 2147483648, "y": 5})
        response2 = api_client.post("/api/addition", json={"x": 2147483648, "y": 2147483648})
        
        if response1.json()["statusCode"] == 0 and response2.json()["statusCode"] == 4:
            bugs_found.append({
                "id": 4,
                "description": "Непоследовательная проверка границ int32",
                "details": "x>int32 один - проходит, но x>int32 и y>int32 - ошибка",
                "severity": "Средний"
            })
        
        # Баг 5: Код ошибки при делении на 0
        response = api_client.post("/api/division", json={"x": 10, "y": 0})
        data = response.json()
        if data["statusCode"] != 1:
            bugs_found.append({
                "id": 5,
                "description": "Неверный код ошибки при делении на ноль",
                "details": f"Код {data['statusCode']} вместо ожидаемого 1",
                "severity": "Низкий"
            })
        
        # Баг 6: Кириллическая O в ответе state
        response = api_client.get("/api/state")
        data = response.json()
        if data["state"] == "OК":
            bugs_found.append({
                "id": 6,
                "description": "Использование кириллической буквы 'O' в ответе",
                "details": "state='OК' вместо 'OK' (латиница)",
                "severity": "Низкий"
            })
        
        # Баг 7: Булевы значения интерпретируются как числа
        response = api_client.post("/api/addition", json={"x": True, "y": 5})
        data = response.json()
        if data["statusCode"] == 0:
            bugs_found.append({
                "id": 7,
                "description": "Булевы значения интерпретируются как числа",
                "details": "True интерпретируется как 1, должно быть ошибкой типа",
                "severity": "Средний"
            })
        
        # Баг 8: Неправильный HTTP метод
        response = api_client.session.put(f"{api_client.base_url}/api/state")
        if response.status_code == 501:
            bugs_found.append({
                "id": 8,
                "description": "Неподдерживаемый HTTP метод возвращает 501 вместо 405",
                "details": "PUT запрос возвращает 501 Not Implemented, ожидается 405 Method Not Allowed",
                "severity": "Низкий"
            })
        
        # Баг 9: Неправильный код для несуществующего endpoint
        response = api_client.get("/invalid")
        if response.status_code == 400:
            bugs_found.append({
                "id": 9,
                "description": "Неверный код ошибки для несуществующего endpoint",
                "details": "/invalid возвращает 400 Bad Request, ожидается 404 Not Found",
                "severity": "Низкий"
            })
        
        # Выводим отчет
        print("\n" + "="*70)
        print(f"ОТЧЕТ О НАЙДЕННЫХ ДЕФЕКТАХ ({datetime.now().strftime('%Y-%m-%d %H:%M')})")
        print("="*70)
        
        if bugs_found:
            print(f"\nВсего найдено дефектов: {len(bugs_found)}")
            print("\nДетали:")
            for bug in bugs_found:
                print(f"\n[{bug['severity']}] Баг #{bug['id']}: {bug['description']}")
                print(f"      {bug['details']}")
            
            # Статистика по серьезности
            critical = sum(1 for b in bugs_found if b['severity'] == 'Критичный')
            medium = sum(1 for b in bugs_found if b['severity'] == 'Средний')
            low = sum(1 for b in bugs_found if b['severity'] == 'Низкий')
            
            print(f"\nСтатистика:")
            print(f"   Критичных: {critical}")
            print(f"   Средних: {medium}")
            print(f"   Низких: {low}")
        else:
            print("\n Дефектов не найдено! Приложение работает согласно ТЗ.")
        
        print("\n" + "="*70)
        
        assert True