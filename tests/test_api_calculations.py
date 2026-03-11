import pytest

class TestAPICalculations:
    # Тесты правильности вычислений с допустимыми входными данными
    
    @pytest.mark.parametrize("x,y,expected", [
        # Сложение
        (2, 3, 5),
        (-5, 10, 5),
        (0, 100, 100),
        (2147483647, 0, 2147483647),
        (-2147483648, 0, -2147483648),
    ])
    def test_addition(self, api_client, ensure_app_running, x, y, expected):
        # Тест сложения
        response = api_client.post("/api/addition", json={"x": x, "y": y})
        assert response.status_code == 200
        data = response.json()
        assert data["statusCode"] == 0
        assert data["result"] == expected
    
    @pytest.mark.parametrize("x,y,expected", [
        (2, 3, 6),
        (-5, 4, -20),
        (0, 100, 0),
        (1000, 0, 0),
        (2147483647, 1, 2147483647),
    ])
    def test_multiplication(self, api_client, ensure_app_running, x, y, expected):
        # Тест умножения
        response = api_client.post("/api/multiplication", json={"x": x, "y": y})
        assert response.status_code == 200
        data = response.json()
        assert data["statusCode"] == 0
        assert data["result"] == expected
    
    @pytest.mark.parametrize("x,y,expected,description", [
        (10, 2, 5, "Обычное деление"),
        (10, 3, 3, "Деление с остатком"),
        (7, 2, 3, "Деление с остатком"),
        (-10, 3, -4, "Отрицательное число"), 
        (100, 25, 4, "Обычное деление"),
    ])
    def test_division(self, api_client, ensure_app_running, x, y, expected, description):
        # Тест целочисленного деления
        response = api_client.post("/api/division", json={"x": x, "y": y})
        assert response.status_code == 200
        data = response.json()
        assert data["statusCode"] == 0
        assert data["result"] == expected, f"Ожидалось {expected} для {x}/{y}. {description}"
    
    @pytest.mark.parametrize("x,y,expected,description", [
        (10, 3, 1, "Обычный остаток"),
        (10, 2, 0, "Деление нацело"),
        (7, 3, 1, "Обычный остаток"),
        (100, 30, 10, "Обычный остаток"),
        (-10, 3, 2, "Отрицательное значение"),  
    ])
    def test_remainder(self, api_client, ensure_app_running, x, y, expected, description):
        #Тест остатка от деления
        response = api_client.post("/api/remainder", json={"x": x, "y": y})
        assert response.status_code == 200
        data = response.json()
        assert data["statusCode"] == 0
        assert data["result"] == expected, f"Ожидалось {expected} для {x}%{y}. {description}"
    
    def test_multiple_operations_sequence(self, api_client, ensure_app_running):
        # Тест последовательности операций
        operations = [
            ("/api/addition", {"x": 5, "y": 3}, 8),
            ("/api/multiplication", {"x": 4, "y": 2}, 8),
            ("/api/division", {"x": 15, "y": 4}, 3),
            ("/api/remainder", {"x": 17, "y": 5}, 2),
        ]
        
        for endpoint, data, expected in operations:
            response = api_client.post(endpoint, json=data)
            assert response.status_code == 200
            result = response.json()
            assert result["statusCode"] == 0
            assert result["result"] == expected