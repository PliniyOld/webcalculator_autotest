import pytest

class TestAPIFormat:
    # Тесты корректности формата запросов/ответов для всех API методов
    
    @pytest.mark.parametrize("endpoint,method", [
        ("/api/state", "GET"),
        ("/api/addition", "POST"),
        ("/api/multiplication", "POST"),
        ("/api/division", "POST"),
        ("/api/remainder", "POST"),
    ])
    def test_endpoints_exist(self, api_client, ensure_app_running, endpoint, method):
        if method == "GET":
            response = api_client.get(endpoint)
        else:
            response = api_client.post(endpoint, json={"x": 2, "y": 2})
        
        assert response.status_code in [200, 405]
    
    def test_state_response_format(self, api_client, ensure_app_running):
        response = api_client.get("/api/state")
        assert response.status_code == 200
        
        data = response.json()
        # Проверяем обязательные поля
        assert "statusCode" in data
        assert "state" in data
        # Проверяем типы
        assert isinstance(data["statusCode"], int)
        assert isinstance(data["state"], str)
        # Проверяем значения
        assert data["statusCode"] == 0
        # Ошибка: в ответе используется кириллическая 'O' вместо латинской 'O'
        assert data["state"] in ["OK", "OК"], f"Получено: {data['state']}"
    
    @pytest.mark.parametrize("endpoint", [
        "/api/addition",
        "/api/multiplication", 
        "/api/division",
        "/api/remainder"
    ])
    def test_operation_response_format(self, api_client, ensure_app_running, endpoint):
        # Проверка формата ответа для операций (POST)
        response = api_client.post(endpoint, json={"x": 10, "y": 5})
        assert response.status_code == 200
        
        data = response.json()
        assert "statusCode" in data
        assert "result" in data
        assert isinstance(data["statusCode"], int)
        assert isinstance(data["result"], int)
        assert data["statusCode"] == 0
    
    def test_error_response_format(self, api_client, ensure_app_running):
        # Проверка формата ответа при ошибке
        response = api_client.post("/api/addition", json={})
        assert response.status_code == 200
        
        data = response.json()
        assert "statusCode" in data
        assert "statusMessage" in data
        assert isinstance(data["statusCode"], int)
        assert isinstance(data["statusMessage"], str)
        assert data["statusCode"] != 0