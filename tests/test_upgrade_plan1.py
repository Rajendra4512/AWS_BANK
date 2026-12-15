import json
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

from app.genai import GatewayConfig, OllamaLocalAdapter


def _setup_app(root, monkeypatch):
    monkeypatch.setenv("AWS_BANK_DATA_DIR", str(Path(root) / "data"))
    monkeypatch.setenv("AWS_BANK_ARTIFACT_DIR", str(Path(root) / "artifacts"))
    monkeypatch.setenv("AWS_BANK_BOOTSTRAP_PASSWORD", "upgrade-plan-admin-123")
    monkeypatch.setenv("AWS_BANK_DEFAULT_LLM_PROVIDER", "offline")
    import app.main as main

    main.DATA = Path(root) / "data"
    main.ART = Path(root) / "artifacts"
    main.DATA.mkdir(parents=True, exist_ok=True)
    main.ART.mkdir(parents=True, exist_ok=True)
    main.DB = main.DATA / "bank.sqlite3"
    main.login_attempts.clear()
    return main


def test_role_separation_autoprovision_and_live_transfer_scoring(monkeypatch):
    with tempfile.TemporaryDirectory() as root:
        main = _setup_app(root, monkeypatch)

        with TestClient(main.app) as admin:
            assert admin.post("/api/login", json={"username": "admin", "password": "upgrade-plan-admin-123"}).status_code == 200
            # Train, evaluate, and promote v1 so live transfers are scored by a real active model
            trained = admin.post("/api/admin/train")
            assert trained.status_code == 200
            v = trained.json()["version"]
            assert admin.post(f"/api/admin/evals/run?version={v}").status_code == 200
            assert admin.post(f"/api/admin/models/{v}/promote").status_code == 200
            # Create a fresh standard user (not pre-seeded in banking.py)
            assert admin.post(
                "/api/admin/users",
                json={"username": "realtime-demo", "password": "demo-user-password-123", "role": "user"},
            ).status_code == 200
            assert admin.post("/api/logout").status_code == 200

        with TestClient(main.app) as user:
            assert user.post("/api/login", json={"username": "realtime-demo", "password": "demo-user-password-123"}).status_code == 200
            # MLOps / Drift / AML admin endpoints must be blocked for standard users
            for path in ("/api/models", "/api/drift", "/api/cases", "/api/admin/realtime/overview", "/api/admin/llm/telemetry"):
                assert user.get(path).status_code == 403, path
            assert user.post("/api/score", json={"amount": 100, "hour": 10, "velocity": 1, "merchant_risk": 0.1, "geo_distance": 5}).status_code == 403
            assert user.post("/api/aml/screen", json={"amount": 15000, "velocity": 2, "cross_border": True, "high_risk_country": True, "customer_age_days": 5}).status_code == 403

            # Customer banking auto-provisions an account on first summary call
            summary = user.get("/api/banking/summary")
            assert summary.status_code == 200
            accts = summary.json()["accounts"]
            assert len(accts) == 1
            acct_id = accts[0]["id"]
            assert accts[0]["balance_minor"] == 5_000_000

            # Customer can use Credit Eligibility & Ask AI Banking Assistant
            assert user.post("/api/credit/assess", json={"income": 800000, "debt": 100000, "credit_utilization": 0.2, "delinquencies": 0, "employment_years": 5}).status_code == 200
            ai = user.post("/api/llm/query", json={"question": "What is my current balance?", "context": "Banking Assistant"})
            assert ai.status_code == 200
            assert "50,000.00" in ai.json()["answer"]

            # High-risk transfer triggers real-time Fraud/AML risk assessment and opens a pending case
            tx = user.post(
                "/api/banking/transfers",
                json={
                    "from_account_id": acct_id,
                    "to_account_id": 1,
                    "amount_minor": 1_500_000,
                    "idempotency_key": "upgrade-risk-tx-0001",
                    "description": "Urgent offshore crypto wire",
                },
            )
            assert tx.status_code == 200
            risk = tx.json()["risk_assessment"]
            assert risk["status"] == "review_required"
            assert risk["model_version"] == v
            assert risk["case_id"] is not None
            assert "large_transaction" in risk["aml_signals"]

        # Admin sees the flagged transfer, case, prediction, and LLM telemetry in real-time overview
        with TestClient(main.app) as admin:
            assert admin.post("/api/login", json={"username": "admin", "password": "upgrade-plan-admin-123"}).status_code == 200
            rt = admin.get("/api/admin/realtime/overview")
            assert rt.status_code == 200
            body = rt.json()
            assert body["models"]["active"]["version"] == v
            assert body["cases"]["pending"] >= 1
            assert body["predictions"]["total"] >= 1
            assert len(body["llm"]["recent_queries"]) >= 1
            assert body["banking"]["account_count"] >= 4


class _FakeResp:
    def __init__(self, payload):
        self._payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return json.dumps(self._payload).encode("utf-8")


def test_ollama_local_adapter_and_graceful_fallback():
    seen = {}

    def ok_opener(req, timeout):
        seen["url"] = req.full_url
        seen["timeout"] = timeout
        return _FakeResp({"message": {"content": "Your balance is INR 50,000.00."}})

    adapter = OllamaLocalAdapter(base_url="http://127.0.0.1:11434", opener=ok_opener)
    res = adapter.generate(
        question="What is my balance?",
        context="Banking Assistant",
        config=GatewayConfig(provider="ollama", model="qwen2.5:3b-instruct-q8_0", timeout_seconds=10),
    )
    assert res.provider == "ollama"
    assert res.model == "qwen2.5:3b-instruct-q8_0"
    assert "50,000.00" in res.text
    assert seen["url"] == "http://127.0.0.1:11434/api/chat"

    def fail_opener(req, timeout):
        raise OSError("connection refused")

    fallback_adapter = OllamaLocalAdapter(
        base_url="http://127.0.0.1:11434",
        opener=fail_opener,
        fallback_fn=lambda q, c: "Fallback banking answer",
    )
    res2 = fallback_adapter.generate(
        question="Help",
        context="",
        config=GatewayConfig(provider="ollama", model="qwen2.5:3b"),
    )
    assert res2.provider == "offline_fallback"
    assert res2.text == "Fallback banking answer"


def test_per_user_conversational_memory_and_ollama_history(monkeypatch):
    captured = {}

    def multi_turn_opener(req, timeout):
        captured["payload"] = json.loads(req.data.decode("utf-8"))
        return _FakeResp({"message": {"content": "Follow-up answer remembering context."}})

    adapter = OllamaLocalAdapter(base_url="http://127.0.0.1:11434", opener=multi_turn_opener)
    adapter.generate(
        question="What did I just ask?",
        context="Banking Assistant",
        config=GatewayConfig(provider="ollama", model="qwen2.5:3b-instruct-q8_0"),
        history=[{"role": "user", "content": "My balance?"}, {"role": "assistant", "content": "INR 50,000."}],
    )
    msgs = captured["payload"]["messages"]
    assert [m["role"] for m in msgs] == ["system", "user", "assistant", "user"]
    assert msgs[1]["content"] == "My balance?"
    assert msgs[3]["content"] == "What did I just ask?"

    with tempfile.TemporaryDirectory() as root:
        main = _setup_app(root, monkeypatch)
        with TestClient(main.app) as admin:
            assert admin.post("/api/login", json={"username": "admin", "password": "upgrade-plan-admin-123"}).status_code == 200
            assert admin.post("/api/admin/users", json={"username": "mem-user-a", "password": "mem-user-a-password-123", "role": "user"}).status_code == 200
            assert admin.post("/api/admin/users", json={"username": "mem-user-b", "password": "mem-user-b-password-123", "role": "user"}).status_code == 200
            admin.post("/api/logout")

        with TestClient(main.app) as ua:
            assert ua.post("/api/login", json={"username": "mem-user-a", "password": "mem-user-a-password-123"}).status_code == 200
            r1 = ua.post("/api/llm/query", json={"question": "How do transfers work?", "mode": "banking", "use_memory": True})
            assert r1.status_code == 200
            assert r1.json()["history_turns"] == 0
            r2 = ua.post("/api/llm/query", json={"question": "How do I download a statement?", "mode": "banking", "use_memory": True})
            assert r2.status_code == 200
            assert r2.json()["history_turns"] == 1
            hist = ua.get("/api/llm/history?mode=banking")
            assert hist.status_code == 200
            assert len(hist.json()["messages"]) == 4

        with TestClient(main.app) as ub:
            assert ub.post("/api/login", json={"username": "mem-user-b", "password": "mem-user-b-password-123"}).status_code == 200
            # User B must have empty isolated memory
            assert ub.get("/api/llm/history?mode=banking").json()["messages"] == []

        with TestClient(main.app) as ua:
            assert ua.post("/api/login", json={"username": "mem-user-a", "password": "mem-user-a-password-123"}).status_code == 200
            assert ua.delete("/api/llm/history?mode=banking").status_code == 200
            assert ua.get("/api/llm/history?mode=banking").json()["messages"] == []
