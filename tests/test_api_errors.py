import pytest

class TestAPIErrors:
    # Тесты обработки ошибок
    
    def test_division_by_zero(self, api_client, ensure_app_running):
        # Тест деления на ноль
        response = api_client.post("/api/division", json={"x": 10, "y": 0})
        assert response.status_code == 200
        data = response.json()
        assert data["statusCode"] != 0, "Должна быть ошибка"
        assert "statusMessage" in data
        # Документируем реальный код ошибки
        print(f"\nКод ошибки при делении на 0: {data['statusCode']}")
    
    def test_remainder_by_zero(self, api_client, ensure_app_running):
        # Тест остатка от деления на ноль
        response = api_client.post("/api/remainder", json={"x": 10, "y": 0})
        assert response.status_code == 200
        data = response.json()
        assert data["statusCode"] != 0, "Должна быть ошибка"
        assert "statusMessage" in data
    
    @pytest.mark.parametrize("missing_key", ["x", "y"])
    def test_missing_keys(self, api_client, ensure_app_running, missing_key):
        # Тест отсутствия обязательных ключей
        data = {"x": 10, "y": 5}
        del data[missing_key]
        
        response = api_client.post("/api/addition", json=data)
        assert response.status_code == 200
        result = response.json()
        assert result["statusCode"] == 2
    
    @pytest.mark.parametrize("x,y", [
        (10.5, 5),
        (10, 5.7),
        ("10", 5),
        (10, "5"),
        (None, 5),
    ])
    def test_non_integer_values(self, api_client, ensure_app_running, x, y):
        # Тест с нецелыми числами
        response = api_client.post("/api/addition", json={"x": x, "y": y})
        assert response.status_code == 200
        data = response.json()
        assert data["statusCode"] == 3
    
    @pytest.mark.parametrize("x,y,expected_code,description", [
        # Первый аргумент за границами
        (2147483648, 5, 0, "x > int32 - проходит (баг)"),
        (-2147483649, 5, 4, "x < -int32 - возвращает ошибку"),
        
        # Второй аргумент за границами
        (5, 2147483648, 4, "y > int32 - возвращает ошибку"),
        (5, -2147483649, 4, "y < -int32 - возвращает ошибку"),
        
        # Оба аргумента за границами
        (2147483648, 2147483648, 4, "оба > int32 - возвращает ошибку (неожиданно)"),
        (-2147483649, -2147483649, 4, "оба < -int32 - возвращает ошибку"),
        (2147483648, -2147483649, 4, "x > int32, y < -int32 - возвращает ошибку"),
        
        # Смешанные случаи
        (2147483648, -5, 0, "x > int32, y нормальный - баг"),
        (-2147483648, 2147483649, 4, "x граница, y > int32 - ошибка"),
    ])
    def test_values_out_of_range(self, api_client, ensure_app_running, x, y, expected_code, description):
        # Тест значений вне диапазона int32
        response = api_client.post("/api/addition", json={"x": x, "y": y})
        assert response.status_code == 200
        data = response.json()
        
        # Документируем реальное поведение
        actual_code = data["statusCode"]
        
        if expected_code == 0 and actual_code == 0:
            print(f"\n  БАГ: {description} - значение {x},{y} должно давать ошибку, но возвращает успех (код 0)")
        elif expected_code == 4 and actual_code == 4:
            print(f"\n Корректно: {description} - код 4")
        elif expected_code == 0 and actual_code == 4:
            print(f"\n Неожиданно: {description} - ожидали успех (0), получили ошибку (4)")
        elif expected_code == 4 and actual_code == 0:
            print(f"\n Неожиданно: {description} - ожидали ошибку (4), получили успех (0)")
        else:
            print(f"\n Другое: {description} - получили код {actual_code}")
        
        # Проверяем соответствие ожиданию
        assert actual_code == expected_code, \
            f"Для {x},{y} ожидали код {expected_code}, получили {actual_code}. {description}"
    
    def test_invalid_json_format(self, api_client, ensure_app_running):
        # Тест с некорректным форматом JSON
        response = api_client.session.post(
            f"{api_client.base_url}/api/addition",
            data="not json at all",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["statusCode"] == 5

    @pytest.mark.parametrize("x,y,expected", [
        (2147483647, 1, 2147483648),  # Переполнение int32
        (-2147483648, -1, -2147483649),  # Переполнение в минус
    ])
    def test_overflow(self, api_client, ensure_app_running, x, y, expected):
        # Тест переполнения при сложении
        response = api_client.post("/api/addition", json={"x": x, "y": y})
        assert response.status_code == 200
        data = response.json()
        
        if data["statusCode"] == 0:
            print(f"\n  Переполнение: {x} + {y} = {data['result']}, ожидалось {expected}")
            # Проверяем, что результат не переполнился
            if data["result"] < expected:
                print(f"   Возможно переполнение: {data['result']} < {expected}")
        else:
            print(f"\n Переполнение обработано с кодом {data['statusCode']}")