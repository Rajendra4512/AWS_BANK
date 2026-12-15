# Lesson schema and controlled module batches

## Reusable lesson schema

Every expanded lesson uses: `id`, `title`, `track`, `status`, `learning_objectives`, `prerequisites`, `beginner_explanation`, `engineer_walkthrough`, `architect_tradeoffs`, `source_refs`, `component_diagram`, `sequence_or_data_flow`, `parameters_and_config`, `security`, `performance`, `scaling`, `cost`, `failure_modes`, `lab_type`, `lab_steps`, `expected_evidence`, `knowledge_check`, `interview_questions`, `model_answers`, `references`, and `boundary`.

## Batch 1 — architecture and application foundations

### 1. AI Architect foundations

- Source refs: `app/main.py`, `docs/03_ARCHITECTURE.md`, `docs/05_ENGINEERING_DESIGN.md`.
- Lab: GUIDED; map browser → FastAPI → SQLite/artifact boundaries.
- Interview focus: choosing a modular monolith under a 1 GB local resource limit.
- Boundary: conceptual architecture is not a cloud deployment.

### 2. AWS_BANK system architecture

- Source refs: `compose.yaml`, `Dockerfile`, `app/main.py`, `app/banking.py`.
- Lab: LIVE only against an approved isolated test app; otherwise GUIDED source inspection.
- Interview focus: migration from SQLite/local artifacts to RDS/S3 while preserving audit and rollback.
- Boundary: AWS resources are reference architecture only.

### 3. Python, FastAPI, and API contracts

- Source refs: Pydantic models and route functions in `app/main.py` and `app/domains.py`.
- Lab: SIMULATED; compare authenticated 200, unauthenticated 401, forbidden 403, and validation 422.
- Interview focus: dependency injection, validation, error contracts, and test isolation.

## Batch 2 — data, ML, and risk

### 4. Synthetic banking data and feature engineering

- Source refs: `app/main.py:synthetic`, transaction models in `app/banking.py`.
- Lab: SIMULATED; inspect feature shape, labels, and ownership fields.
- Interview focus: leakage, privacy, temporal windows, and feature lineage.

### 5. Model selection and evaluation

- Source refs: `app/main.py:train`, `app/domains.py:active_model_eval`.
- Lab: SIMULATED; compare precision, recall, F1, PR-AUC, calibration, and cost matrix.
- Interview focus: explainability versus nonlinear challenger models.

### 6. Credit risk and AML workflows

- Source refs: `app/domains.py:credit`, `app/domains.py:aml`, `app/domains.py:review`, `app/banking.py`.
- Lab: GUIDED; trace alert creation and independent reviewer separation.
- Interview focus: PD/LGD/EAD limitations, sanctions boundaries, and maker-checker controls.

## Batch 3 — MLOps and governance

### 7. Training, registry, promotion, rollback, and drift

- Source refs: `app/main.py:train`, `promote`, `rollback`, `psi`, `drift_check`.
- Lab: SIMULATED; inspect the candidate-to-active gate and rollback evidence.
- Interview focus: canary, lineage, artifact signing, and delayed labels.

### 8. Audit, governance, and secure operations

- Source refs: `audit()` in `app/main.py`, domain events, `docs/18_RELEASE_GATES.md`.
- Lab: GUIDED; correlate actor/action/evidence without exposing secrets.
- Interview focus: independent validation, immutable audit, access review, and incident response.

### 9. Docker and cloud architecture

- Source refs: `Dockerfile`, `compose.yaml`, `docs/21_AWS_DEPLOYMENT_RUNBOOK.md`, `docs/22_AZURE_DEPLOYMENT_RUNBOOK.md`.
- Lab: CONCEPTUAL; compare local protections with ECS/RDS/S3/Secrets Manager and Azure equivalents.
- Interview focus: IAM, network isolation, observability, cost, DR, and rollback.

## Batch 4 — GenAI, LLMOps, and retrieval

### 10. LLM fundamentals and inference parameters

- Source refs: `app/genai.py`, `app/domains.py:query`, `docs/14_LLMOPS.md`.
- Lab: SIMULATED; reason about tokens, timeout, output limits, and provider errors.
- Interview focus: model selection, latency, cost, and untrusted output.

### 11. Provider abstraction and BYOK

- Source refs: `app/genai.py:OpenAICompatibleAdapter`, `provider_status`, `app/domains.py` provider routes.
- Lab: SIMULATED with mocked transport; verify missing key and policy-disabled paths.
- Interview focus: environment interim versus secret-manager rotation and revocation.

### 12. RAG and evaluation

- Source refs: `app/domains.py:retrieve_lessons`, `rag_query`, `rag_eval`, `security_eval`.
- Lab: SIMULATED; verify citations, abstention, Recall@K, MRR, and prompt-injection boundaries.
- Interview focus: lexical retrieval versus vector retrieval, grounding, and evaluation limits.

## Batch 5 — agents, HITL, and capstone

### 13. Agentic AI and HITL

- Source refs: `app/domains.py:agent_eval`, `app/banking.py` service/request authorization.
- Lab: CONCEPTUAL; model planned → awaiting human → executed/denied states with zero unauthorized tools.
- Interview focus: durable checkpoints, idempotency, approvals, and recovery.

### 14. AI governance and enterprise interviews

- Source refs: `docs/18_RELEASE_GATES.md`, `docs/20_BACKLOG.md`, `app/index.html` governance UI.
- Lab: GUIDED; classify implemented, simulated, conceptual, and release-blocked controls.
- Interview focus: architecture decision records, risk acceptance, privacy, and cost.

### 15. Capstone release review

- Source refs: all verified routes plus `learning_academy_hardening_logs` evidence.
- Lab: GUIDED; produce a source-only PASS/PARTIAL/BLOCKED package using synthetic identities.
- Interview focus: defend the release boundary and list the one next control required before deployment.

## Expansion rule

The representative module establishes the quality template. The remaining modules are mapped in five controlled batches; each remains explicitly labeled by implementation status and lab safety boundary. No module title is treated as completion evidence by itself.
