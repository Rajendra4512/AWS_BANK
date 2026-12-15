import os
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient


AUTHORED_SLUGS = [
    "module-01-mlops-lifecycle",
    "module-02-system-architecture",
    "module-03-fastapi-api-contracts",
    "module-04-synthetic-data-features",
    "module-05-model-evaluation",
    "module-06-credit-aml",
    "module-07-registry-drift",
    "module-08-governance-audit",
    "module-09-docker-cloud",
    "module-10-llm-fundamentals",
    "module-11-byok-provider",
    "module-12-rag-evaluation",
    "module-13-agents-hitl",
    "module-14-ai-governance",
    "module-15-capstone",
]

CANONICAL_MAPPING = {
    "foundations": "module-00-ai-architect-foundations",
    "system": "module-02-system-architecture",
    "ml": "module-05-model-evaluation",
    "mlops": "module-07-registry-drift",
    "llm-fundamentals": "module-10-llm-fundamentals",
    "llmops": "module-11-byok-provider",
    "rag": "module-12-rag-evaluation",
    "agents": "module-13-agents-hitl",
    "hitl": "module-06-credit-aml",
    "evaluation": "module-14-ai-governance",
    "aws": "module-09-docker-cloud",
    "azure": "module-12-azure-comparison",
    "security": "module-08-governance-audit",
    "capstone": "module-15-capstone",
    "interview": "module-15-interview-prep",
}


def _isolated_app(root, monkeypatch):
    monkeypatch.setenv("AWS_BANK_DATA_DIR", str(Path(root) / "data"))
    monkeypatch.setenv("AWS_BANK_ARTIFACT_DIR", str(Path(root) / "artifacts"))
    monkeypatch.setenv("AWS_BANK_BOOTSTRAP_PASSWORD", "runtime-academy-admin-123")
    import app.main as main

    main.DATA = Path(root) / "data"
    main.ART = Path(root) / "artifacts"
    main.DATA.mkdir(parents=True, exist_ok=True)
    main.ART.mkdir(parents=True, exist_ok=True)
    main.DB = main.DATA / "bank.sqlite3"
    main.login_attempts.clear()
    return main


def test_all_authored_lessons_are_loaded_and_renderable(monkeypatch):
    html = (Path(__file__).parents[1] / "app" / "index.html").read_text(encoding="utf-8")
    assert "authoredLessonMap" in html
    assert "loadAuthoredLessons" in html
    with tempfile.TemporaryDirectory() as root:
        main = _isolated_app(root, monkeypatch)
        with TestClient(main.app) as client:
            assert client.post("/api/login", json={"username": "admin", "password": "runtime-academy-admin-123"}).status_code == 200
            response = client.get("/api/lessons")
            assert response.status_code == 200
            lessons = {row["slug"]: row for row in response.json()}

            assert set(AUTHORED_SLUGS).issubset(lessons)
            for slug in AUTHORED_SLUGS:
                content = lessons[slug]["content"]
                assert len(content) > 500
                assert all(marker in content for marker in ("Learning objectives", "source-code walkthrough", "mermaid", "Practical lab", "Troubleshooting", "Interview questions"))


def test_canonical_learning_modules_map_to_distinct_runtime_content(monkeypatch):
    html = (Path(__file__).parents[1] / "app" / "index.html").read_text(encoding="utf-8")
    assert all(slug in html for slug in CANONICAL_MAPPING.values())
    assert len(set(CANONICAL_MAPPING.values())) == len(CANONICAL_MAPPING)
    with tempfile.TemporaryDirectory() as root:
        main = _isolated_app(root, monkeypatch)
        with TestClient(main.app) as client:
            assert client.post("/api/login", json={"username": "admin", "password": "runtime-academy-admin-123"}).status_code == 200
            lessons = {row["slug"]: row for row in client.get("/api/lessons").json()}
            assert set(CANONICAL_MAPPING.values()).issubset(lessons)
            assert "AI architect foundations" in lessons[CANONICAL_MAPPING["foundations"]]["content"]
            assert "Azure architecture comparison" in lessons[CANONICAL_MAPPING["azure"]]["content"]
            assert "AI architect interview preparation" in lessons[CANONICAL_MAPPING["interview"]]["content"]


def test_learning_catalog_is_admin_only_and_has_continuous_source_grounded_lessons(monkeypatch):
    with tempfile.TemporaryDirectory() as root:
        main = _isolated_app(root, monkeypatch)
        with TestClient(main.app) as admin:
            assert admin.post("/api/login", json={"username": "admin", "password": "runtime-academy-admin-123"}).status_code == 200
            response = admin.get("/api/learning/catalog")
            assert response.status_code == 200
            catalog = response.json()
            assert len(catalog) == 15
            assert all(entry["archify_diagram"] for entry in catalog)
            diagram = admin.get("/api/learning/diagrams/system-architecture")
            assert diagram.status_code == 200
            assert "AWS_BANK: local runtime architecture" in diagram.text
            assert "connect-src 'none'" in diagram.headers["content-security-policy"]
            assert admin.get("/api/learning/diagrams/../../main.py").status_code in (404, 422)
            expected_sections = ["Learning objectives", "Beginner explanation", "Technical explanation", "Enterprise design and trade-offs", "Architecture flow", "Step-by-step source-code walkthrough", "Practical exercise (optional)", "Common mistakes", "Security and architecture trade-offs", "Interview questions and answers", "Summary and revision notes"]
            assert all(list(entry["sections"]) == expected_sections for entry in catalog)
            assert all(entry["diagram"] and entry["duration_minutes"] > 0 for entry in catalog)
            assert all(entry["lab"]["minimum"] <= entry["lab"]["default"] <= entry["lab"]["maximum"] for entry in catalog)
            assert all(len(entry["assessment"]["options"]) >= 3 and entry["assessment"]["correct_index"] >= 0 for entry in catalog)
            assert all("Source files:" in entry["sections"]["Step-by-step source-code walkthrough"] for entry in catalog)
            assert all(len(entry["sections"]["Beginner explanation"]) > 250 for entry in catalog)
            assert "Verified symbol:" in next(x for x in catalog if x["slug"] == "module-02-system-architecture")["sections"]["Step-by-step source-code walkthrough"]
            assert "not required to mark the lesson read" in next(x for x in catalog if x["slug"] == "module-02-system-architecture")["sections"]["Practical exercise (optional)"].lower()
            admin.post("/api/admin/users", json={"username": "catalog-reader", "password": "catalog-reader-123", "role": "user"})
            admin.post("/api/logout")
        with TestClient(main.app) as user:
            assert user.post("/api/login", json={"username": "catalog-reader", "password": "catalog-reader-123"}).status_code == 200
            assert user.get("/api/learning/catalog").status_code == 403
            assert user.get("/api/learning/diagrams/system-architecture").status_code == 403


def test_runtime_progress_preserves_legacy_rows_and_isolates_admin_edit(monkeypatch):
    with tempfile.TemporaryDirectory() as root:
        main = _isolated_app(root, monkeypatch)
        with TestClient(main.app) as admin:
            assert admin.post("/api/login", json={"username": "admin", "password": "runtime-academy-admin-123"}).status_code == 200
            with main.db() as connection:
                connection.execute(
                    "INSERT INTO learning_progress(username,slug,completed,last_visited,exercise_status,updated) VALUES(?,?,?,?,?,?)",
                    ("admin", "lifecycle", 1, "now", "passed", "now"),
                )
            assert admin.put("/api/learning/progress/module-01-mlops-lifecycle", json={"completed": True, "exercise_status": "passed"}).status_code == 200
            progress = {row["slug"]: row for row in admin.get("/api/learning/progress").json()}
            assert progress["lifecycle"]["completed"] == 1
            assert progress["module-01-mlops-lifecycle"]["completed"] == 1
            assert admin.post("/api/admin/users", json={"username": "academy-reader", "password": "academy-reader-123", "role": "user"}).status_code == 200
            admin.post("/api/logout")

        with TestClient(main.app) as user:
            assert user.post("/api/login", json={"username": "academy-reader", "password": "academy-reader-123"}).status_code == 200
            assert user.get("/api/lessons").status_code == 403
            assert user.get("/api/learning/progress").status_code == 403
            assert user.put("/api/learning/progress/module-01-mlops-lifecycle", json={"completed": True, "exercise_status": "passed"}).status_code == 403
            assert user.put(
                "/api/admin/lessons/module-01-mlops-lifecycle",
                json={"title": "Unauthorized", "content": "This must not be written by a normal user."},
            ).status_code == 403
