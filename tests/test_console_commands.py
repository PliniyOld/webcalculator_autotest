import pytest
import time

class TestConsoleCommands:
    
    def test_help_command(self, run_app):
        # Проверка команды --help
        result = run_app("--help")
        assert result.returncode == 0
        assert "usage:" in result.stdout
    
    def test_start_stop_sequence(self, run_app, api_client):
        # Start
        result = run_app("start")
        assert result.returncode == 0
        time.sleep(2)
        
        # Проверяем, что сервер работает
        response = api_client.get("/api/state")
        assert response.status_code == 200
        
        # Stop
        result = run_app("stop")
        assert result.returncode == 0