import os
import secrets
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient


def test_admin_login_reset_and_role_boundaries():
    with tempfile.TemporaryDirectory() as root:
        bootstrap_password = secrets.token_urlsafe(18)
        reset_password = secrets.token_urlsafe(18)
        customer_password = secrets.token_urlsafe(18)
        os.environ["AWS_BANK_DATA_DIR"] = root + "/data"
        os.environ["AWS_BANK_ARTIFACT_DIR"] = root + "/artifacts"
        os.environ["AWS_BANK_BOOTSTRAP_PASSWORD"] = bootstrap_password
        os.environ["AWS_BANK_SESSION_SECRET"] = secrets.token_urlsafe(24)

        import app.main as main

        main.DATA = Path(root) / "data"
        main.ART = Path(root) / "artifacts"
        main.DATA.mkdir(parents=True, exist_ok=True)
        main.ART.mkdir(parents=True, exist_ok=True)
        main.DB = main.DATA / "bank.sqlite3"
        main.login_attempts.clear()

        with TestClient(main.app) as client:
            assert client.post("/api/login", json={"username": "admin", "password": bootstrap_password}).status_code == 200
            assert client.get("/api/admin/users").status_code == 200
            assert client.post("/api/login", json={"username": "admin", "password": "wrong-password"}).status_code == 401

            with main.db() as connection:
                before = connection.execute("SELECT rowid, role FROM users WHERE username='admin'").fetchone()

            assert client.put(
                "/api/admin/users/admin/password",
                json={"password": reset_password},
            ).status_code == 200

            with main.db() as connection:
                after = connection.execute("SELECT rowid, role, password FROM users WHERE username='admin'").fetchone()
                audit = connection.execute(
                    "SELECT 1 FROM audit WHERE action='user.reset_password' AND actor='admin'"
                ).fetchone()
            assert (after[0], after[1]) == (before[0], before[1])
            assert ":" in after[2] and audit is not None

            client.post("/api/logout")
            assert client.post("/api/login", json={"username": "admin", "password": bootstrap_password}).status_code == 401
            assert client.post("/api/login", json={"username": "admin", "password": reset_password}).status_code == 200

            assert client.post(
                "/api/admin/users",
                json={"username": "regular-test-user", "password": customer_password, "role": "user"},
            ).status_code == 200
            client.post("/api/logout")
            assert client.post(
                "/api/login", json={"username": "regular-test-user", "password": customer_password}
            ).status_code == 200
            assert client.get("/api/admin/users").status_code == 403


def test_password_change_invalidates_session_and_login_throttle_is_generic():
    with tempfile.TemporaryDirectory() as root:
        bootstrap_password = secrets.token_urlsafe(18)
        new_password = secrets.token_urlsafe(18)
        os.environ["AWS_BANK_DATA_DIR"] = root + "/data"
        os.environ["AWS_BANK_ARTIFACT_DIR"] = root + "/artifacts"
        os.environ["AWS_BANK_BOOTSTRAP_PASSWORD"] = bootstrap_password
        import app.main as main

        main.DATA = Path(root) / "data"
        main.ART = Path(root) / "artifacts"
        main.DATA.mkdir(parents=True, exist_ok=True)
        main.ART.mkdir(parents=True, exist_ok=True)
        main.DB = main.DATA / "bank.sqlite3"
        main.login_attempts.clear()

        with TestClient(main.app) as client:
            for _ in range(5):
                assert client.post('/api/login', json={'username': 'admin', 'password': 'wrong'}).status_code == 401
            throttled = client.post('/api/login', json={'username': 'admin', 'password': 'wrong'})
            assert throttled.status_code == 429
            assert 'Too many login attempts' in throttled.json()['detail']

            main.login_attempts.clear()
            assert client.post('/api/login', json={'username': 'admin', 'password': bootstrap_password}).status_code == 200
            changed = client.put('/api/me/password', json={'current_password': bootstrap_password, 'new_password': new_password})
            assert changed.status_code == 200
            assert changed.json()['relogin_required'] is True
            assert client.get('/api/me').status_code == 401

        with TestClient(main.app) as client:
            assert client.post('/api/login', json={'username': 'admin', 'password': bootstrap_password}).status_code == 401
            assert client.post('/api/login', json={'username': 'admin', 'password': new_password}).status_code == 200
