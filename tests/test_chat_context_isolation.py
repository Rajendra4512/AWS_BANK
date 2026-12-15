import tempfile
from pathlib import Path

from fastapi.testclient import TestClient


def test_chat_is_authenticated_and_user_progress_is_isolated(monkeypatch):
    with tempfile.TemporaryDirectory() as root:
        monkeypatch.setenv('AWS_BANK_DATA_DIR', str(Path(root) / 'data'))
        monkeypatch.setenv('AWS_BANK_ARTIFACT_DIR', str(Path(root) / 'artifacts'))
        monkeypatch.setenv('AWS_BANK_BOOTSTRAP_PASSWORD', 'isolation-admin-password-123')
        import app.main as main
        main.DATA = Path(root) / 'data'
        main.DATA.mkdir(parents=True, exist_ok=True)
        main.ART = Path(root) / 'artifacts'
        main.ART.mkdir(parents=True, exist_ok=True)
        main.DB = main.DATA / 'bank.sqlite3'
        main.login_attempts.clear()

        with TestClient(main.app) as admin_client:
            assert admin_client.post('/api/login', json={'username': 'admin', 'password': 'isolation-admin-password-123'}).status_code == 200
            assert admin_client.post('/api/admin/users', json={'username': 'learner-a', 'password': 'learner-a-password-123', 'role': 'user'}).status_code == 200
            assert admin_client.post('/api/admin/users', json={'username': 'learner-b', 'password': 'learner-b-password-123', 'role': 'user'}).status_code == 200
            assert admin_client.post('/api/logout').status_code == 200

        with TestClient(main.app) as user_a:
            assert user_a.post('/api/login', json={'username': 'learner-a', 'password': 'learner-a-password-123'}).status_code == 200
            assert user_a.post('/api/llm/query', json={'question': 'What does MLflow track?', 'context': 'Banking Assistant'}).status_code == 200
            assert user_a.put('/api/learning/progress/lifecycle', json={'completed': True, 'exercise_status': 'passed'}).status_code == 403
            assert user_a.get('/api/admin/providers/status').status_code == 403

        with TestClient(main.app) as user_b:
            assert user_b.post('/api/login', json={'username': 'learner-b', 'password': 'learner-b-password-123'}).status_code == 200
            assert user_b.get('/api/learning/progress').status_code == 403
