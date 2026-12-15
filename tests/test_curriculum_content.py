from pathlib import Path

from app.learning_content import MODULE_CATALOG


ROOT = Path(__file__).resolve().parents[1]
CURRICULUM = ROOT / "learning_academy_hardening_logs" / "curriculum"


def _assert_modules_in_file(filename: str, module_numbers: range) -> None:
    path = CURRICULUM / filename
    text = path.read_text(encoding="utf-8")
    assert path.is_file()
    for number in module_numbers:
        assert f"## Module {number} " in text
    for heading in ("Objectives", "Technical", "Diagram", "Lab", "Troubleshooting", "Interview answers"):
        assert heading.lower() in text.lower(), f"{heading} missing from {filename}"
    assert "app/" in text or "compose.yaml" in text or "Dockerfile" in text
    assert "source-only" in text.lower() or "simulated" in text.lower() or "guided" in text.lower() or "conceptual" in text.lower()


def test_batch_01_foundations_have_full_depth_content():
    _assert_modules_in_file("batch_01_foundations.md", range(2, 5))


def test_batch_02_ml_risk_have_full_depth_content():
    _assert_modules_in_file("batch_02_ml_risk.md", range(5, 8))


def test_batch_03_governance_cloud_have_full_depth_content():
    _assert_modules_in_file("batch_03_governance_cloud.md", range(8, 11))


def test_batch_04_llmops_rag_have_full_depth_content():
    _assert_modules_in_file("batch_04_llmops_rag.md", range(11, 13))


def test_batch_05_agents_governance_capstone_have_full_depth_content():
    _assert_modules_in_file("batch_05_agents_governance_capstone.md", range(13, 16))


def test_all_fifteen_modules_are_individually_authored():
    paths = [CURRICULUM / "module_01_mlops_lifecycle_complete.md"] + sorted(CURRICULUM.glob("batch_*.md"))
    text = "\n".join(path.read_text(encoding="utf-8") for path in paths)
    assert "Representative module: MLOps lifecycle" in text
    for number in range(2, 16):
        assert f"## Module {number} " in text
    assert sum(text.count(f"## Module {number} ") for number in range(2, 16)) == 14


def test_runtime_catalog_source_paths_and_walkthrough_excerpts_are_real():
    for module in MODULE_CATALOG:
        source_paths = [ROOT / relative for relative in module["source_files"]]
        assert source_paths, module["slug"]
        assert all(path.is_file() for path in source_paths), module["slug"]
        excerpt = module["source_excerpt"]
        assert excerpt.strip(), module["slug"]
        assert any(excerpt in path.read_text(encoding="utf-8") for path in source_paths), module["slug"]
