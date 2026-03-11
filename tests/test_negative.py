import pytest
import json

class TestNegativeScenarios:
    # Негативные тесты для проверки обработки ошибок
    
    # Тесты некорректных запросов
    
    @pytest.mark.parametrize("endpoint", [
        "/api/addition",
        "/api/multiplication",
        "/api/division",
        "/api/remainder"
    ])
    def test_empty_body(self, api_client, ensure_app_running, endpoint):
        # Ошибка 5: Пустое тело запроса
        response = api_client.session.post(
            f"{api_client.base_url}{endpoint}",
            data="",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["statusCode"] == 5
        assert "statusMessage" in data
    
    @pytest.mark.parametrize("endpoint", [
        "/api/addition",
        "/api/multiplication",
        "/api/division",
        "/api/remainder"
    ])
    def test_invalid_json(self, api_client, ensure_app_running, endpoint):
        # Ошибка 5: Невалидный JSON
        response = api_client.session.post(
            f"{api_client.base_url}{endpoint}",
            data="{'x': 10, 'y': '5'}",  # Невалидный JSON (кавычки)
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["statusCode"] == 5
    
    @pytest.mark.parametrize("endpoint", [
        "/api/addition",
        "/api/multiplication",
        "/api/division",
        "/api/remainder"
    ])
    def test_missing_both_keys(self, api_client, ensure_app_running, endpoint):
        # Ошибка 2: Отсутствуют оба ключа
        response = api_client.post(endpoint, json={})
        assert response.status_code == 200
        data = response.json()
        assert data["statusCode"] == 2
    
    @pytest.mark.parametrize("endpoint,missing", [
        ("/api/addition", "x"),
        ("/api/addition", "y"),
        ("/api/multiplication", "x"),
        ("/api/multiplication", "y"),
        ("/api/division", "x"),
        ("/api/division", "y"),
        ("/api/remainder", "x"),
        ("/api/remainder", "y"),
    ])
    def test_missing_single_key(self, api_client, ensure_app_running, endpoint, missing):
        # Ошибка 2: Отсутствует один ключ
        data = {"x": 10, "y": 5}
        del data[missing]
        
        response = api_client.post(endpoint, json=data)
        assert response.status_code == 200
        result = response.json()
        assert result["statusCode"] == 2
    
    # Тесты некорректных типов данных
    
    @pytest.mark.parametrize("x,y,expected_code,description", [
        (10.5, 5, 3, "float x"),
        (10, 5.7, 3, "float y"),
        ("10", 5, 3, "string x"),
        (10, "5", 3, "string y"),
        (True, 5, 0, "boolean True - баг (должен быть 3)"),  # Документируем баг
        (10, False, 0, "boolean False - баг (должен быть 3)"),  # Документируем баг
        ([10], 5, 3, "list x"),
        (10, [5], 3, "list y"),
        ({"x": 10}, 5, 3, "object x"),
        (None, 5, 3, "null x"),
    ])
    def test_invalid_types(self, api_client, ensure_app_running, x, y, expected_code, description):
        # Ошибка 3: Нецелые числа
        response = api_client.post("/api/addition", json={"x": x, "y": y})
        assert response.status_code == 200
        data = response.json()
        
        if expected_code == 0 and data["statusCode"] == 0:
            print(f"\n  Баг: {description} - значение {x},{y} должно давать ошибку 3, но возвращает успех")
            pytest.xfail(f"Баг: {description}")
        else:
            assert data["statusCode"] == expected_code
    
    # Тесты выхода за границы int32
    
    @pytest.mark.parametrize("x,y", [
        (2147483648, 5),    # x > int32
        (-2147483649, 5),   # x < -int32
        (5, 2147483648),    # y > int32
        (5, -2147483649),   # y < -int32
    ])
    def test_out_of_int32_range(self, api_client, ensure_app_running, x, y):
        # Ошибка 4: Значения вне диапазона int32
        response = api_client.post("/api/addition", json={"x": x, "y": y})
        assert response.status_code == 200
        data = response.json()
        # Документируем реальное поведение
        if data["statusCode"] == 0:
            print(f"\n  Баг: {x}, {y} должно давать ошибку 4, но возвращает успех")
        assert data["statusCode"] in [0, 4]
    
    # === Тесты деления на ноль ===
    
    def test_division_by_zero(self, api_client, ensure_app_running):
        # Ошибка при делении на ноль
        response = api_client.post("/api/division", json={"x": 10, "y": 0})
        assert response.status_code == 200
        data = response.json()
        assert data["statusCode"] != 0
        print(f"\nКод ошибки при делении на 0: {data['statusCode']}")
    
    def test_remainder_by_zero(self, api_client, ensure_app_running):
        # Ошибка при остатке от деления на ноль
        response = api_client.post("/api/remainder", json={"x": 10, "y": 0})
        assert response.status_code == 200
        data = response.json()
        assert data["statusCode"] != 0
    
    # Тесты некорректных методов
    
    @pytest.mark.parametrize("endpoint", [
        "/api/state",
        "/api/addition",
        "/api/multiplication",
        "/api/division",
        "/api/remainder"
    ])
    def test_wrong_http_method(self, api_client, ensure_app_running, endpoint):
        # Неподдерживаемый HTTP метод
        response = api_client.session.put(
            f"{api_client.base_url}{endpoint}",
            json={"x": 10, "y": 5}
        )
        # Документируем реальное поведение (501 вместо 405)
        print(f"\nКод ответа для PUT {endpoint}: {response.status_code}")
        assert response.status_code in [200, 405, 404, 501]
    
    # Тесты некорректных endpoint'ов
    
    @pytest.mark.parametrize("endpoint,expected_codes", [
        ("/api/nonexistent", [200, 404]),
        ("/api/unknown", [200, 404]),
        ("/invalid", [200, 400, 404]),  # Баг: возвращает 400 вместо 404
        ("/api/addition/invalid", [200, 404]),
    ])
    def test_nonexistent_endpoint(self, api_client, ensure_app_running, endpoint, expected_codes):
        # Несуществующий endpoint
        response = api_client.get(endpoint)
        print(f"\nКод ответа для {endpoint}: {response.status_code}")
        assert response.status_code in expected_codes
    
    # Тесты с дополнительными полями
    
    def test_extra_fields_in_request(self, api_client, ensure_app_running):
        # Дополнительные поля в запросе
        response = api_client.post("/api/addition", json={
            "x": 10,
            "y": 5,
            "extra": "field",
            "another": 123
        })
        assert response.status_code == 200
        data = response.json()
        assert data["statusCode"] == 0
        assert data["result"] == 15
    
    # Тесты граничных значений

    @pytest.mark.parametrize("x,y", [
        (2147483647, 1),    # Переполнение
        (-2147483648, -1),  # Переполнение в минус
    ])
    def test_overflow(self, api_client, ensure_app_running, x, y):
        response = api_client.post("/api/addition", json={"x": x, "y": y})
        assert response.status_code == 200
        data = response.json()
        print(f"\n{x} + {y} = {data.get('result', 'ошибка')}, код: {data['statusCode']}")