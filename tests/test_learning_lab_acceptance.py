import re
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient


def test_learning_manifest_and_representative_module_are_usable(monkeypatch):
    html = (Path(__file__).parents[1] / 'app' / 'index.html').read_text(encoding='utf-8')
    manifest = re.search(r"const learningModules=\[(?P<body>[\s\S]*?)\];let learningProgress", html)
    assert manifest
    assert manifest.group('body').count("{id:'") == 15

    with tempfile.TemporaryDirectory() as root:
        monkeypatch.setenv('AWS_BANK_DATA_DIR', str(Path(root) / 'data'))
        monkeypatch.setenv('AWS_BANK_ARTIFACT_DIR', str(Path(root) / 'artifacts'))
        monkeypatch.setenv('AWS_BANK_BOOTSTRAP_PASSWORD', 'learning-admin-password-123')
        import app.main as main
        main.DATA = Path(root) / 'data'
        main.DATA.mkdir(parents=True, exist_ok=True)
        main.ART = Path(root) / 'artifacts'
        main.ART.mkdir(parents=True, exist_ok=True)
        main.DB = main.DATA / 'bank.sqlite3'

        with TestClient(main.app) as client:
            assert client.get('/api/lessons').status_code == 401
            assert client.post('/api/login', json={'username': 'admin', 'password': 'learning-admin-password-123'}).status_code == 200
            lessons = client.get('/api/lessons').json()
            lifecycle = next(row for row in lessons if row['slug'] == 'lifecycle')
            assert len(lifecycle['content']) > 300
            assert all(term in lifecycle['content'] for term in ('Goal:', 'Flow:', 'Code:'))
            assert client.put('/api/learning/progress/lifecycle', json={'completed': True, 'exercise_status': 'passed'}).status_code == 200
            progress = client.get('/api/learning/progress').json()
            assert next(row for row in progress if row['slug'] == 'lifecycle')['completed'] == 1
