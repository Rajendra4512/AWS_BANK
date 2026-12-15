# AWS_BANK — AI Architect Learning Academy, Real GenAI, BYOK, IAM & Security

**Status:** Authoritative source-development specification. **Deployment is not authorized.**

## 0. Project context and boundaries

- Git source: `C:\Users\raj45\OneDrive\Desktop\AWS_BANK_project\AWS_BANK_git_sync`
- Feature branch: `feature/ai-architect-learning-academy-iam-hardening` (reuse if present; inspect Git status/worktrees before any branch operation).
- Running local app: `http://localhost:7005`; Docker container `aws-bank-app`; Compose project `aws_bank`, service `aws-bank`.
- Legacy deployment/data source: `C:\Users\raj45\OneDrive\Desktop\AWS_BANK_project\AWS_BANK_enterprise_v1\AWS_BANK`.
- Protected backup: `C:\Users\raj45\OneDrive\Desktop\AWS_BANK_project\aws_bank_restore_backup\20261117-194905`.
- Log root: `learning_academy_hardening_logs/` in Git source.
- Preserve existing SQLite data, model artifacts, admin credentials, Git changes, Docker containers/networks/volumes, AWS resources, and existing banking behavior.
- **No Docker rebuild/recreate/restart, AWS deployment or cloud resource creation, live database migration, credential reset, paid external LLM call, destructive Git command, or automatic commit/push without separate explicit approval.**
- Maintain the lightweight FastAPI + existing frontend modular monolith. No unapproved heavyweight AI frameworks, microservices, vector DBs, or architecture rewrites.

## 1. Execution strategy (mandatory)

**Build the shared GenAI foundation first, then enhance the 15 Learning Academy modules using that foundation.** Do not mass-produce static lessons before validating a working shared AI gateway and chat integration. A BYOK UI or mocked response is **not** proof of real GenAI.

Execute in bounded phases: **inventory → minimal design → implementation → targeted tests → evidence → checkpoint → next phase**. Do not attempt all phases in one uninterrupted run. Resume from the last *verified* checkpoint; do not repeat completed work. Work on independent authorized tasks if another task is approval-blocked. Stop at a true approval boundary, not merely because a browser test requires deployment.

**Known evidence from uploaded checkpoint and acceptance (2026-11-18):** source acceptance PARTIAL; 46 tests passed and 5 skipped, syntax checks passed, Gitleaks reported no leaks; offline gateway, masked provider status and Ask AI source panel reportedly implemented. Real provider adapter, secure BYOK rotation/revocation, browser validation and security hardening incomplete. No external LLM call, Docker deployment or AWS deployment performed. These are *reported results*, not a substitute for verifying code. Correct checkpoint inconsistency: phase 1 is simultaneously listed as completed and pending; distinguish offline foundation complete from real provider integration pending. Never claim entire project GO based on these tests.

## 2. Phase 0 — Baseline and installed tool inventory

Inspect targeted files only: Git status/branch/worktrees, current architecture, relevant FastAPI routes, frontend, authentication/RBAC, Admin Console, password flows, Learning Lab, existing LLMOps/GenAI/BYOK, deterministic retrieval/RAG, evaluation, test fixtures, deployment constraints and prior logs. Classify each feature: VERIFIED / IMPLEMENTED-UNVERIFIED / PARTIAL / SIMULATED / CONCEPTUAL / ABSENT. Identify existing reusable services before adding code.

Discover actually installed tools/plugins/skills. Where relevant, use Unslop (UI), Archify (architecture), Graphify (diagrams), SonarQube/SonarLint, Semgrep, Gitleaks, Trivy, Playwright, Pytest, Git tooling and codebase-learning. Do not claim unavailable tools were used; do not install unnecessary tooling or grant external tools unrestricted credentials/host access. Record tools and versions.

**Gate 0:** baseline, source gaps, branch safety, tools and security architecture documented.

## 3. Phase 1 — Shared real GenAI gateway

Reuse existing `app/genai.py` and related code if appropriate. Create one server-side provider-neutral inference abstraction serving both Tutor and Banking Assistant, with authenticated FastAPI API, RBAC, context assembly, provider adapter, error handling, timeouts, supported model parameters, input/output limits, per-user rate limits, token usage, estimated costs, safe audit metadata and budget enforcement. Prefer completing one existing provider (Gemini/OpenAI/Anthropic as appropriate) before adding others. AWS Bedrock is a later approved provider, not an immediate cloud requirement. Do not hardcode credentials, fake provider responses, or label deterministic responses as real LLM inference. Use mocked provider calls in automated tests; real provider test requires separate approval and credentials.

**Gate 1:** adapter contract, success/error/timeout/missing-key, auth, quota, cost controls and mock inference pass. Record separate status `INTEGRATION_READY` versus `REAL_PROVIDER_VERIFIED`.

## 4. Phase 2 — Secure BYOK administration

Reuse existing admin/provider configuration. Admin-only **AI Providers & BYOK** screen: provider/model selection, masked key status, secure key entry, rotation/replacement/revocation, server-side connection test, supported parameter controls (temperature, max output tokens, timeout only where supported), request/user limits, cost estimates, budget caps, error status and audit metadata. Keys never returned after submission, never logged, never stored in plaintext SQLite. Prefer an existing secure secret manager; if none exists, support server-side environment secrets and document that persistence/rotation awaits approved secure storage. No live schema migrations without approval. Do not invent custom crypto.

**Gate 2:** secret handling, admin authorization, failure paths, rotation/revocation or explicitly documented safe limitations tested. Never call BYOK alone 'GenAI working'.

## 5. Phase 3 — Integrated Ask AI chat (foundation gate)

Create a professional accessible floating **Ask AI** control with open/close, mode switch, new/clear conversation, loading/error/cancel (where feasible), provider indicator, optional usage/cost, bounded authorized context, retention policy, and responsive layout. Never automatically send entire pages or secrets to providers. Enforce server-side auth, per-user conversation isolation and no cross-role access.

**AI Architect Tutor:** beginner→engineer→architect explanations, verified source/code/API walkthroughs, diagrams, labs, interview simulations and answer evaluation. Use actual retrieved code excerpts or curated verified documentation; never fabricate paths/line numbers/citations or claim dynamic repository access when absent.

**Banking Assistant:** explain *authorized synthetic* transactions, fraud/credit/AML/model registry/drift/workflows; strictly read-only. No fund movement, loan decision, password/role change, model promotion, arbitrary SQL, arbitrary script or unauthorized external URL fetching. Treat LLM output as untrusted; no prompt-based permission overrides.

**Gate 3 (mandatory before bulk curriculum expansion):** gateway + BYOK + both chat modes pass isolated API/frontend tests, RBAC, context isolation, cost/rate controls and error states. Browser tests requiring new deployment remain explicitly PENDING, not silently passed. Do not conflate mock chat with verified real provider inference.

## 6. Phase 4 — Admin IAM and password security

Inspect before modifying. Reuse existing user creation/listing, roles, activation/deactivation, admin reset and audit. Fill verified gaps; protect last active admin; enforce RBAC in backend. Provide self-service password change with current password, confirmation, secure existing hashing, safe session invalidation, generic invalid-login feedback, login throttling and non-sensitive audit events. No automatic password reset, credential exposure, privilege escalation or destructive migration.

**Gate 4:** targeted admin/normal user, auth, session and browser-independent tests pass; actual browser verification separately tracked.

## 7. Phase 5 — Curriculum architecture and mapping

Retain the **15 existing modules** and preserve their identifiers/progress where possible. Inspect actual module list rather than inventing replacements. Build reusable lesson structure: objectives, prerequisites, beginner explanation, technical depth, architect trade-offs, real code references, diagrams, labs, expected results, quizzes, interviews/model answers, progress, Tutor context. Map every current app capability and every requested topic to one or more modules. Clearly mark implemented vs partial vs simulated vs conceptual/reference.

Coverage must include: system architecture, Python/FastAPI/HTML/JS/APIs/SQLite, auth/RBAC, synthetic banking, fraud/credit/AML, ML training/inference/evaluation, registry/promotion/rollback/drift, MLOps, LLMs/tokenization/embeddings/inference/parameters, real GenAI/BYOK, LLMOps, RAG (current deterministic vs future vector), agentic AI/LangGraph (reference unless implemented), HITL, AI evals/governance, Docker, AWS IAM/network/compute/storage/deployment, Azure comparison, observability, security, cost, DR and interview architecture decisions.

**Gate 5:** module/lesson schema and verified code/topic mapping approved by source evidence.

## 8. Phase 6 — Detailed modules in bounded batches

First build **one complete representative module** to high educational quality; validate it before building remaining modules in batches of 2–3. Each substantive lesson should include: objectives/prerequisites; simple explanation; why it exists; detailed internals; AWS_BANK actual source paths/functions/inputs/outputs and line-specific references only if verified; API/data flow; component and sequence diagrams; parameters; alternative designs; security/performance/scaling/cost; failures and troubleshooting; safe practical lab with expected outcome; quizzes; interview questions with model answers; architect trade-offs and takeaways. No generic filler, fabricated code, or shallow one-paragraph lessons.

**Gate 6:** representative module quality, code mapping, UI readability, labs and Tutor context verified; batch progress tracked per module, not merely module title presence.

## 9. Phase 7 — Diagrams, practical labs and assessments

Use Mermaid/Graphify/Archify when actually available. Diagram current vs reference architecture separately: system, auth, transaction, fraud, credit, AML, training, model registry, drift, GenAI/BYOK, Tutor context, Banking Assistant authorization, RAG reference, agentic reference, Docker and AWS. Render and validate diagrams. Labs labeled **LIVE / SIMULATED / GUIDED / CONCEPTUAL**; no arbitrary browser code execution; authorized APIs only; confirm state changes. Persist per-user progress safely; provide scored checks, rationale and interview practice. No schema changes without approval.

**Gate 7:** diagrams, labs, assessments, isolation and progress verified.

## 10. Phase 8 — Unslop visual/UX pass

Use installed Unslop if available, else equivalent documented design review. Keep existing branding and 3-column Learning Academy (left module/lesson nav, center teaching/code/diagrams/labs, right evidence/Tutor/progress). Improve typography, hierarchy, sidebar, scrolling, contrast, responsive behavior, chat, Admin Console, forms, code blocks, loading/error states, accessibility and keyboard navigation. Use established icons; avoid decorative AI-generated symbols, gradients and unrelated redesign. Browser validation against new source requires approved local deployment; source/static/JS tests do not replace browser evidence.

**Gate 8:** visual changes validated with available evidence; mark deployed browser checks pending if not authorized.

## 11. Phase 9 — Security and AI governance

Targeted security review: authentication, RBAC, sessions, CSRF/XSS, passwords, secret storage, input validation, prompt injection, untrusted LLM output, unauthorized context, data leakage, quota/budget enforcement, provider errors, logs, audit, synthetic-data isolation. Use installed Semgrep/Gitleaks/Trivy/SonarQube where relevant, without broad unnecessary scans. Admin visibility: provider/model, usage, tokens, estimated cost, latency, errors, configuration changes, audit; avoid storing full sensitive prompts by default. Prioritize reproducible issues; no unrelated refactor.

**Gate 9:** no unresolved critical/high issues in delivered scope, or document explicit blockers and acceptance risks.

## 12. Phase 10 — Integrated source acceptance

Run targeted unit/API/JS/frontend tests first; then relevant regression, role/auth/security and browser tests only when authorized environment is available. Mock provider calls for normal tests. Verify missing/invalid keys, provider timeout, cost/rate limits, admin/normal user, cross-user isolation, password flows, Tutor and Banking Assistant, lessons, code refs, diagrams, labs, progress and banking regressions. Capture actual counts, commands and failures. Separate statuses:

1. `SOURCE_ACCEPTANCE` (GO/PARTIAL/NO-GO)
2. `REAL_GENAI_VERIFICATION` (VERIFIED/NOT_VERIFIED)
3. `LOCAL_DOCKER_DEPLOYMENT` (AUTHORIZED/NOT_AUTHORIZED/COMPLETED)
4. `POST_DEPLOYMENT_ACCEPTANCE` (GO/PARTIAL/NOT_STARTED)
5. `AWS_DEPLOYMENT` (AUTHORIZED/NOT_AUTHORIZED/COMPLETED)

**Gate 10:** do not declare source GO until required source scope, tests, security and evidence pass. If browser validation cannot occur without Docker approval, report source readiness separately and keep browser/post-deploy pending.

## 13. Required logs and checkpoints

Maintain one canonical directory `learning_academy_hardening_logs/` (reuse existing files; do not erase prior evidence):

- `00_BASELINE_INVENTORY.md`
- `01_EXISTING_TOOLS_AND_PLUGINS.md`
- `02_GAP_ANALYSIS.md`
- `03_ARCHITECTURE_PLAN.md`
- `04_GENAI_GATEWAY.md`
- `05_BYOK_CONFIGURATION.md`
- `06_AI_CHAT.md`
- `07_ADMIN_IAM.md`
- `08_PASSWORD_MANAGEMENT.md`
- `09_CURRICULUM_MAP.md`
- `10_MODULE_CONTENT.md`
- `11_SOURCE_CODE_WALKTHROUGHS.md`
- `12_ARCHITECTURE_DIAGRAMS.md`
- `13_LABS_AND_ASSESSMENTS.md`
- `14_UNSLOP_UI_UX.md`
- `15_SECURITY_AND_GOVERNANCE.md`
- `16_IMPLEMENTATION_RESULTS.md`
- `17_TEST_RESULTS.md`
- `18_BROWSER_VALIDATION.md`
- `19_REGRESSION_RESULTS.md`
- `20_DEFECT_TRACKER.md`
- `21_DEPLOYMENT_READINESS.md`
- `22_FINAL_ACCEPTANCE.md`
- `CHECKPOINT.json`, `EXECUTION_STATUS.md`, `CHANGED_FILES.md`, `COMMAND_LOG.md`
- subdirectories `genai/`, `curriculum/`, `diagrams/`, `labs/`, `security/`, `evidence/` as needed.

If preexisting logs use different names, **preserve them** and map to the canonical names without destructive rename. `CHECKPOINT.json` is the single authoritative checkpoint. Each update must be atomically written (temp file then replace), JSON-validated, and include current phase/subtask, completed/pending/blocked work, last verified command/test, modified files, risks, next action, approvals, five independent acceptance statuses, and timestamp. Update after each verified milestone and before ending a session; preserve failure evidence and append command results. On restart read master plan, AGENTS.md if present, checkpoint and latest acceptance first. Correct inconsistent completed/pending entries without deleting historical evidence.

## 14. Agent efficiency and stop rules

Search filenames/imports/symbols before reading; open only relevant sections. Avoid whole-repo scans, repeated reads, full test suite after tiny edits, duplicate services/docs, unneeded installations, speculative refactors and excessive status messages. Log relevant commands and findings, not secrets. Keep user summaries short. Do not mark tests run if not run; do not claim UI verified from source-only tests; do not mark real GenAI verified without actual authorized provider response. Continue source tasks through phase gates, but pause when approval is genuinely needed. No background work or deployment is authorized by this file.

## 15. Completion handoff

Provide branch, phases completed/pending, changed files, actual test pass/fail/skip counts, real provider status, security findings, module coverage, tools actually used, checkpoint path, five acceptance statuses, blockers and **exactly one next action**. If incomplete, say PARTIAL and give the precise resumption step. The final result must be demonstrable in code and evidence, not just a report.
