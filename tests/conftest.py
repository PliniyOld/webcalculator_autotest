import pytest
import subprocess
import pathlib
import time
import requests
import os

@pytest.fixture
def app_path():
    return pathlib.Path(__file__).parent.parent / "app" / "webcalculator.exe"

@pytest.fixture
def run_app(app_path):
    def _run_app(*args):
        cmd = [str(app_path)] + list(args)
        print(f"\nВыполняем команду: {cmd}")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=10
        )
        return result
    return _run_app

@pytest.fixture(scope="session")
def default_port():
    return 17678

@pytest.fixture(scope="session")
def default_host():
    return "127.0.0.1"

@pytest.fixture
def api_url(default_host, default_port):
    return f"http://{default_host}:{default_port}"

@pytest.fixture
def api_client(api_url):
    # Фикстура для удобной работы с API
    class APIClient:
        def __init__(self, base_url):
            self.base_url = base_url
            self.session = requests.Session()
        
        def get(self, endpoint, **kwargs):
            url = f"{self.base_url}{endpoint}"
            return self.session.get(url, timeout=5, **kwargs)
        
        def post(self, endpoint, json=None, **kwargs):
            url = f"{self.base_url}{endpoint}"
            return self.session.post(url, json=json, timeout=5, **kwargs)
    
    return APIClient(api_url)

@pytest.fixture
def ensure_app_running(run_app, api_url):
    # Фикстура, гарантирующая, что приложение запущено
    # Запускаем приложение
    run_app("start")
    time.sleep(2)
    
    # Проверяем, что оно действительно запущено
    max_attempts = 5
    for i in range(max_attempts):
        try:
            response = requests.get(f"{api_url}/api/state", timeout=2)
            if response.status_code == 200:
                return
        except:
            pass
        time.sleep(1)
    
    pytest.fail("Не удалось запустить приложение")

@pytest.fixture(autouse=True)
def cleanup_after_test(run_app):
    # Фикстура, которая останавливает сервер после каждого теста
    yield
    try:
        run_app("stop")
        time.sleep(1)
    except:
        pass

@pytest.fixture
def log_file_path():
    local_app_data = os.environ.get('LOCALAPPDATA', '')
    return pathlib.Path(local_app_data) / "webcalculator" / "webcalculator.log"