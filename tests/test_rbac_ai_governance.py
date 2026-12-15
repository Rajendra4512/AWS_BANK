import tempfile
from pathlib import Path

from fastapi.testclient import TestClient


def _app(root, monkeypatch):
    monkeypatch.setenv("AWS_BANK_DATA_DIR", str(Path(root) / "data"))
    monkeypatch.setenv("AWS_BANK_ARTIFACT_DIR", str(Path(root) / "artifacts"))
    monkeypatch.setenv("AWS_BANK_BOOTSTRAP_PASSWORD", "rbac-governance-admin-123")
    import app.main as main

    main.DATA = Path(root) / "data"
    main.ART = Path(root) / "artifacts"
    main.DATA.mkdir(parents=True, exist_ok=True)
    main.ART.mkdir(parents=True, exist_ok=True)
    main.DB = main.DATA / "bank.sqlite3"
    main.login_attempts.clear()
    return main


def test_privileged_learning_and_governance_routes_are_admin_only(monkeypatch):
    with tempfile.TemporaryDirectory() as root:
        main = _app(root, monkeypatch)
        with TestClient(main.app) as admin:
            assert admin.post("/api/login", json={"username": "admin", "password": "rbac-governance-admin-123"}).status_code == 200
            assert admin.post("/api/admin/users", json={"username": "reader", "password": "reader-password-123", "role": "user"}).status_code == 200
            assert admin.post("/api/logout").status_code == 200

        with TestClient(main.app) as anonymous:
            for path in ("/api/lessons", "/api/learning/progress", "/api/evals", "/api/admin/providers/status", "/api/admin/governance/summary"):
                assert anonymous.get(path).status_code == 401
            assert anonymous.post("/api/rag/query", json={"question": "MLflow", "top_k": 3}).status_code == 401

        with TestClient(main.app) as user:
            assert user.post("/api/login", json={"username": "reader", "password": "reader-password-123"}).status_code == 200
            for path in ("/api/lessons", "/api/learning/progress", "/api/evals", "/api/admin/providers/status", "/api/admin/governance/summary"):
                assert user.get(path).status_code == 403
            assert user.put("/api/learning/progress/module-01-mlops-lifecycle", json={"completed": True, "exercise_status": "passed"}).status_code == 403
            assert user.post("/api/rag/query", json={"question": "MLflow", "top_k": 3}).status_code == 403
            assert user.post("/api/llm/query", json={"question": "Explain the app", "context": "AI Architect Tutor"}).status_code == 403
            assert user.post("/api/llm/query", json={"question": "Explain a synthetic banking workflow", "context": "Banking Assistant"}).status_code == 200


def test_admin_can_use_tutor_and_learning_routes(monkeypatch):
    with tempfile.TemporaryDirectory() as root:
        main = _app(root, monkeypatch)
        with TestClient(main.app) as client:
            assert client.post("/api/login", json={"username": "admin", "password": "rbac-governance-admin-123"}).status_code == 200
            assert client.get("/api/lessons").status_code == 200
            assert client.get("/api/learning/progress").status_code == 200
            assert client.post("/api/rag/query", json={"question": "What does MLflow track?", "top_k": 3}).status_code == 200
            assert client.post("/api/llm/query", json={"question": "Explain the app", "context": "AI Architect Tutor"}).status_code == 200
            assert client.get("/api/evals").status_code == 200
            assert client.get("/api/admin/providers/status").status_code == 200
            assert client.get("/api/admin/governance/summary").status_code == 200
