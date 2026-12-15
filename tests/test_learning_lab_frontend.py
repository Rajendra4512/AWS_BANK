from pathlib import Path


INDEX_HTML = Path(__file__).parents[1] / "app" / "index.html"


def test_learning_evidence_is_module_scoped_and_survives_rerender():
    html = INDEX_HTML.read_text(encoding="utf-8")

    assert "let learningEvidenceResults={}" in html
    assert "learningEvidenceResults[m.id]||''" in html
    assert "learningEvidenceResults[m.id]='Running bounded evidence check...'" in html
    assert "learningEvidenceResults[m.id]=JSON.stringify(result,null,2)" in html
    assert "learningEvidenceResults[m.id]='Evidence check failed: '+e.message" in html
    assert "learningEvidenceResults={};location.reload()" in html


def test_learning_evidence_has_one_bound_click_listener():
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert html.count("lr.addEventListener('click',()=>run(runLearningEvidence))") == 1


def test_shared_ask_ai_panel_uses_existing_gateway_and_modes():
    html = INDEX_HTML.read_text(encoding="utf-8")

    assert 'id="askAiButton"' in html
    assert 'AI Architect Tutor' in html
    assert 'Banking Assistant' in html
    assert "api('/llm/query','POST'" in html
    assert 'No external provider, financial action, or sensitive record is sent.' in html


def test_learning_academy_workspace_has_directory_navigation_and_continuous_lesson():
    html = INDEX_HTML.read_text(encoding="utf-8")
    for element_id in (
        "learningTotalModules", "learningTotalLessons", "learningCompletedModules",
        "learningCompletionPercent", "learningSearch", "learningSectionNav",
        "learningPrevious", "learningNext", "learningContinue", "learningDifficulty",
        "learningDiagram",
        "learningSectionProgress", "learningSectionMeter", "learningLabInput",
        "learningLabExecute", "learningAssessmentOptions", "learningAssessmentSubmit",
        "learningDiagramZoom", "learningAskTutor",
    ):
        assert f'id="{element_id}"' in html
    assert "academySectionNames" in html
    assert "11-part continuous lesson" in html
    assert "lesson-outline" in html
    assert "archify-embed" in html
    assert "api/learning/diagrams/" in html
    assert "sandbox=\"allow-scripts\"" in html
    assert "Lesson marked read" in html
    assert "exercise_status=previous.exercise_status||'not_started'" in html
    assert "copy-code" in html
    assert "learning/catalog" in html
    assert "academyRunSafeLab" in html
    assert "academyCheckAssessment" in html
    assert "client-side synthetic simulation" in html


def test_all_fifteen_modules_have_distinct_bounded_lab_scenarios():
    html = INDEX_HTML.read_text(encoding="utf-8")
    expected_modules = (
        "foundations", "system", "ml", "mlops", "llm-fundamentals", "llmops",
        "rag", "agents", "hitl", "evaluation", "aws", "azure", "security",
        "capstone", "interview",
    )
    start = html.index("function academyLabInterpretation(")
    end = html.index("async function academyRunSafeLab", start)
    lab_function = html[start:end]
    for module_id in expected_modules:
        assert f"case'{module_id}':" in lab_function, module_id
    assert "default:throw Error('No validated lab exists for module '+id)" in lab_function
    assert "Bounded input '+value+' accepted" not in lab_function
