import pytest
import requests
import time

class TestAppManagement:
    # Тесты управления приложением
    
    def test_default_host_and_port(self, run_app, default_host, default_port):
        # Проверка значений по умолчанию
        result = run_app("start")
        assert result.returncode == 0
        time.sleep(2)
        
        url = f"http://{default_host}:{default_port}/api/state"
        response = requests.get(url, timeout=5)
        assert response.status_code == 200
        data = response.json()
        assert data["state"] in ["OK", "OК"]
    
    @pytest.mark.parametrize("host,port", [
        ("localhost", 18080),
        ("127.0.0.1", 19090),
        pytest.param("0.0.0.0", 20000, marks=pytest.mark.xfail(reason="0.0.0.0 не доступен для подключения клиентом")),
    ])
    def test_custom_host_and_port(self, run_app, host, port):
        # Проверка запуска с указанием host и port
        result = run_app("start", host, str(port))
        assert result.returncode == 0
        time.sleep(2)
        
        url = f"http://{host}:{port}/api/state"
        try:
            response = requests.get(url, timeout=5)
            assert response.status_code == 200
            data = response.json()
            assert data["state"] in ["OK", "OК"]
        except requests.exceptions.ConnectionError:
            if host == "0.0.0.0":
                pytest.skip("0.0.0.0 не доступен для подключения - это нормально")
            else:
                raise
    
    def test_start_with_only_host(self, run_app, default_port):
        # Проверка запуска только с host (порт должен быть по умолчанию)
        host = "localhost"
        result = run_app("start", host)
        assert result.returncode == 0
        time.sleep(2)
        
        url = f"http://{host}:{default_port}/api/state"
        response = requests.get(url, timeout=5)
        assert response.status_code == 200
    
    def test_stop_command(self, run_app):
        # Проверка остановки приложения
        run_app("start")
        time.sleep(2)
        
        result = run_app("stop")
        assert result.returncode == 0
        time.sleep(1)
        
        with pytest.raises(requests.exceptions.ConnectionError):
            requests.get("http://127.0.0.1:17678/api/state", timeout=2)
    
    def test_restart_command(self, run_app, default_host, default_port):
        # Проверка перезапуска приложения
        run_app("start")
        time.sleep(2)
        
        result = run_app("restart")
        assert result.returncode == 0
        time.sleep(2)
        
        url = f"http://{default_host}:{default_port}/api/state"
        response = requests.get(url, timeout=5)
        assert response.status_code == 200
    
    def test_restart_without_start(self, run_app):
        # Проверка restart без предварительного запуска
        result = run_app("restart")
        assert result.returncode == 1
        assert "не запущен" in result.stdout
    
    def test_show_log_command(self, run_app):
        # Проверка показа логов
        run_app("start")
        time.sleep(1)
        
        result = run_app("show_log")
        assert result.returncode == 0
        assert len(result.stdout) > 0