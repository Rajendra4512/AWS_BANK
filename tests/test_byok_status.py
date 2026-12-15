import tempfile
from pathlib import Path

from fastapi.testclient import TestClient


def test_provider_status_is_masked_and_admin_only(monkeypatch):
    with tempfile.TemporaryDirectory() as root:
        monkeypatch.setenv('AWS_BANK_DATA_DIR', str(Path(root) / 'data'))
        monkeypatch.setenv('AWS_BANK_ARTIFACT_DIR', str(Path(root) / 'artifacts'))
        monkeypatch.setenv('AWS_BANK_BOOTSTRAP_PASSWORD', 'test-admin-password-123')
        monkeypatch.setenv('OPENAI_API_KEY', 'do-not-return-this')
        monkeypatch.setenv('AWS_BANK_ENABLE_EXTERNAL_INFERENCE', 'true')
        import app.main as main
        main.DATA = Path(root) / 'data'
        main.DATA.mkdir(parents=True, exist_ok=True)
        main.ART = Path(root) / 'artifacts'
        main.ART.mkdir(parents=True, exist_ok=True)
        main.DB = main.DATA / 'bank.sqlite3'

        with TestClient(main.app) as client:
            assert client.get('/api/admin/providers/status').status_code == 401
            assert client.post('/api/login', json={'username': 'admin', 'password': 'test-admin-password-123'}).status_code == 200
            response = client.get('/api/admin/providers/status')
            assert response.status_code == 200
            body = response.json()
            assert body['secret_values_exposed'] is False
            assert next(x for x in body['providers'] if x['provider'] == 'openai')['configured'] is True
            assert 'do-not-return-this' not in response.text


def test_openai_provider_requires_credential_and_never_falls_back_to_plaintext(monkeypatch):
    with tempfile.TemporaryDirectory() as root:
        monkeypatch.setenv('AWS_BANK_DATA_DIR', str(Path(root) / 'data'))
        monkeypatch.setenv('AWS_BANK_ARTIFACT_DIR', str(Path(root) / 'artifacts'))
        monkeypatch.setenv('AWS_BANK_BOOTSTRAP_PASSWORD', 'test-admin-password-456')
        monkeypatch.delenv('OPENAI_API_KEY', raising=False)
        import app.main as main
        main.DATA = Path(root) / 'data'
        main.DATA.mkdir(parents=True, exist_ok=True)
        main.ART = Path(root) / 'artifacts'
        main.ART.mkdir(parents=True, exist_ok=True)
        main.DB = main.DATA / 'bank.sqlite3'

        with TestClient(main.app) as client:
            assert client.post('/api/login', json={'username': 'admin', 'password': 'test-admin-password-456'}).status_code == 200
            payload = {
                'provider': 'openai', 'model_identifier': 'mock-model', 'temperature': 0,
                'max_output_tokens': 64, 'timeout_seconds': 2, 'max_retries': 0,
                'token_budget': 64, 'cost_ceiling': 0, 'prompt_version': 'test-openai',
                'tracing': True, 'safety_mode': True,
            }
            assert client.put('/api/admin/llm-settings', json=payload).status_code == 200
            response = client.post('/api/llm/query', json={'question': 'Explain the model'})
            assert response.status_code == 503
            assert 'disabled by policy' in response.json()['detail'].lower()
