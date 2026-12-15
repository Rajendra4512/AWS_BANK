"""Runtime Learning Academy content shipped inside the application image."""

import ast
from pathlib import Path


def _lesson(number, title, objectives, walkthrough, diagram, lab, tradeoffs, interview):
    return f"""## Module {number} — {title}

### Learning objectives and prerequisites
{objectives}

### Technical explanation and source-code walkthrough
{walkthrough}

### Architecture diagram and data flow
```mermaid
{diagram}
```

### Practical lab — SAFE / SOURCE-ONLY
{lab}

### Troubleshooting, security, and architectural trade-offs
{tradeoffs}

### Interview questions and model answers
{interview}

### Assessment and takeaways
Explain the control boundary, identify one implemented behavior and one explicit production gap, then cite the source path used. A complete answer must distinguish synthetic, simulated, conceptual, and deployment-dependent evidence.
"""


AUTHORED_LESSONS = [
    ("module-01-mlops-lifecycle", "MLOps lifecycle and governed promotion", _lesson(
        1, "MLOps lifecycle and governed promotion",
        "Trace synthetic data through training, evaluation, artifact storage, human promotion, inference, and drift. Prerequisites: Python, HTTP, and binary-classification basics.",
        "`app/main.py:219` synthetic() creates seeded features; `:244` train() records metrics and a candidate artifact; `app/domains.py:123` evaluates a holdout; `app/main.py:285` promote() requires evidence; `:340` score() serves only the active version; `:347` and `:355` compute and persist PSI/drift evidence.",
        "flowchart LR\n  Data[Seeded synthetic data] --> Train[train]\n  Train --> Candidate[(candidate + artifact)]\n  Candidate --> Gate[quality evidence]\n  Gate --> Promote[admin approval]\n  Promote --> Score[active scoring]\n  Score --> Drift[PSI investigation]",
        "SIMULATED: read the model-governance tests, identify the assertion requiring fresh evidence, and explain why a drift alert cannot auto-promote a model. Use isolated data only; do not call a container or provider.",
        "The local pipeline is CPU-first and synchronous, with SQLite metadata and local artifacts. Production needs lineage, signed artifacts, independent validation, managed storage, queues, canary rollout, and rollback evidence. Drift is a review signal, not proof of performance failure.",
        "Q: Why separate candidate and active? A: To prevent unapproved artifacts from serving decisions. Q: Where can GenAI fit? A: A bounded read-only explanation layer; it must never promote, transfer funds, or override approval."
    )),
    ("module-02-system-architecture", "AWS_BANK system architecture", _lesson(
        2, "AWS_BANK system architecture",
        "Trace browser, FastAPI, SQLite, artifacts, and container boundaries; compare the local modular monolith with an AWS reference design. Prerequisites: HTTP and Docker vocabulary.",
        "`app/main.py` owns startup, authentication, model lifecycle, and HTML routes; `app/domains.py` owns risk/LLMOps/RAG routes; `app/banking.py` owns ledger routes. `Dockerfile` copies `app/` into the image and `compose.yaml` provides constrained localhost execution. The `/` route serves the frontend source.",
        "flowchart LR\n Browser --> API[FastAPI modular monolith]\n API --> Auth[session + RBAC]\n API --> DB[(SQLite metadata/ledger/audit)]\n API --> Artifacts[(joblib artifacts)]\n API --> HTML[HTML/JavaScript]",
        "GUIDED: inspect `Dockerfile`, `compose.yaml`, and the three app modules. Build a boundary table listing owner, data, failure mode, and production replacement. Do not build or start Docker.",
        "The monolith is inspectable and low-cost but SQLite is not horizontally scalable. A cloud design would use private ingress, RDS, S3, Secrets Manager, IAM, TLS, observability, and rollback controls; those are reference boundaries, not deployment evidence.",
        "Q: Why keep a monolith? A: It preserves a small auditable learning system until scale or ownership justifies splitting. Q: What is the first cloud boundary? A: Least-privilege identity and private network ingress, not merely a new container."
    )),
    ("module-03-fastapi-api-contracts", "Python, FastAPI, and API contracts", _lesson(
        3, "Python, FastAPI, and API contracts",
        "Explain startup initialization, Pydantic validation, dependency injection, status codes, and isolated TestClient behavior.",
        "`app/main.py` creates tables at startup, defines request models with bounds, resolves principals through dependencies, and returns 401/403/422 for authentication, role, and validation failures. Domain routes repeat the authenticated dependency boundary in `app/domains.py`.",
        "sequenceDiagram\n Client->>FastAPI: JSON + session cookie\n FastAPI->>Pydantic: validate\n FastAPI->>Auth: resolve principal/role\n Auth-->>FastAPI: user or 401/403\n FastAPI->>SQLite: bounded query\n FastAPI-->>Client: response/status",
        "SIMULATED: use isolated API tests to exercise unauthenticated, valid, malformed, and normal-user/admin requests. Expected statuses are distinct and no live database is touched.",
        "Global module state can leak between tests unless DATA, ART, DB, environment, and login attempts are isolated. Pydantic bounds protect inputs but production still needs CSRF, TLS, centralized observability, and stronger identity controls.",
        "Q: Why dependency injection? A: It centralizes policy and makes route tests deterministic. Q: Why generic auth errors? A: To reduce account and role enumeration."
    )),
    ("module-04-synthetic-data-features", "Synthetic banking data and feature engineering", _lesson(
        4, "Synthetic banking data and feature engineering",
        "Explain seeded labels, feature vectors, ownership, leakage, and privacy boundaries. Prerequisites: basic statistics and arrays.",
        "`app/main.py:219` synthetic() creates amount, hour, velocity, merchant risk, distance, and imbalanced labels. `app/banking.py` stores synthetic customers and integer-minor ledger values while applying ownership and staff checks. These labels are educational, not production fraud evidence.",
        "flowchart LR\n Seed[seeded RNG] --> Features[bounded features]\n Features --> Labels[synthetic labels]\n Features --> Model[training/scoring]\n User --> Ownership[ownership check]\n Ownership --> Ledger[(integer-minor ledger)]",
        "SIMULATED: generate a small seeded sample in an isolated test, compare repeated seeds, and trace a customer request through the ownership check. Never use real customer data.",
        "Synthetic labels can hide leakage, calibration, fairness, and delayed-outcome problems. Integer minor units avoid floating-point ledger drift. Production requires lineage, temporal joins, privacy classification, and out-of-time validation.",
        "Q: What is leakage? A: A future or outcome-derived feature unavailable at decision time. Q: Why seed data? A: Reproducible educational evidence, not realism."
    )),
    ("module-05-model-evaluation", "Model selection and evaluation", _lesson(
        5, "Model selection and evaluation",
        "Explain LogisticRegression selection, imbalance metrics, thresholds, calibration, and quality gates.",
        "`app/main.py:244` trains a balanced LogisticRegression pipeline and records precision, recall, F1, PR-AUC, sample count, and fraud rate. `app/domains.py:123` evaluates a holdout and applies recall/FPR thresholds. The 0.5 threshold is instructional.",
        "flowchart LR\n Data --> Split[stratified split]\n Split --> Fit[balanced LogisticRegression]\n Fit --> Metrics[precision/recall/F1/PR-AUC]\n Metrics --> Gate[recall/FPR gate]\n Gate -->|pass| Review[human review]\n Gate -->|fail| Block[promotion blocked]",
        "SIMULATED: compare precision and recall in the model-governance tests and locate the assertion that blocks promotion without fresh evidence.",
        "Accuracy is misleading under imbalance. A linear model is fast and explainable but misses nonlinear interactions. Real lending/fraud decisions need real labels, temporal validation, fairness, calibration, cost matrices, and independent validation.",
        "Q: Why PR-AUC? A: It is informative for rare positive classes. Q: Why not auto-promote? A: Model-risk governance requires review and rollback evidence."
    )),
    ("module-06-credit-aml", "Credit risk and AML workflows", _lesson(
        6, "Credit risk and AML workflows",
        "Distinguish the credit heuristic from PD and trace AML signal → case → independent review. Prerequisites: RBAC and risk vocabulary.",
        "`app/domains.py` credit() computes a transparent index and disclaims calibrated lending use; aml() applies synthetic amount, velocity, geography, and age rules; review() rejects requester self-review. `app/banking.py` enforces ownership/staff access.",
        "sequenceDiagram\n User->>API: POST /api/aml/screen\n API->>Rules: bounded synthetic rules\n Rules->>Cases: pending case\n Reviewer->>API: POST /api/cases/{id}/review\n API-->>Reviewer: maker-checker decision + audit",
        "GUIDED / synthetic only: trace a synthetic alert and show that the requester cannot approve their own case. Do not use sanctions data or move funds.",
        "Rules are not sanctions screening and credit output is not PD/LGD/EAD. Production adds CDD, watchlists, evidence retention, adverse-action explanations, analyst workflows, and jurisdictional controls.",
        "Q: Why maker-checker? A: It separates initiation from approval. Q: What is the key AI boundary? A: Read-only assistance cannot grant authority or execute a sensitive action."
    )),
    ("module-07-registry-drift", "Training, registry, rollback, and drift", _lesson(
        7, "Training, registry, rollback, and drift",
        "Operate candidate/active/archived states and interpret PSI without confusing drift with performance.",
        "`app/main.py:244` creates candidates; `:285` promotes verified candidates; `:311` rolls back; `:347` computes PSI; `:355` stores drift and next action. No automatic retraining or promotion occurs.",
        "stateDiagram-v2\n [*] --> Candidate\n Candidate --> Active: evidence + approval\n Active --> Archived: newer approval\n Archived --> Active: verified rollback\n Active --> Investigation: PSI alert",
        "SIMULATED: compare shift 0 and shift 0.8 behavior and inspect the persisted next action. Expected result: drift creates investigation evidence only.",
        "Stale evidence and missing artifacts block promotion. A local registry is explainable but not multi-instance; production needs signed artifacts, lineage, canary rollout, and independent approval.",
        "Q: What does rollback require? A: A verified historical artifact and approval evidence. Q: Why not retrain on alert? A: Distribution change does not prove labeled performance failure."
    )),
    ("module-08-governance-audit", "Audit, governance, and secure operations", _lesson(
        8, "Audit, governance, and secure operations",
        "Correlate actor/action/detail records and separate implemented controls from release requirements.",
        "`app/main.py` audit() records actor, action, and safe detail metadata; domain operations use record() in `app/domains.py`. `docs/18_RELEASE_GATES.md` identifies CSRF, MFA, immutable logs, encryption, and independent validation as production gaps.",
        "flowchart LR\n Action[authenticated action] --> Policy[RBAC/policy]\n Policy --> Operation[bounded operation]\n Operation --> Audit[(audit metadata)]\n Audit --> Review[evidence review / incident response]",
        "GUIDED: select a synthetic login, progress, or training event and identify actor, action, timestamp, and non-secret details. No credentials are logged.",
        "SQLite audit is application-managed, not immutable compliance evidence. Production needs append-only storage, retention, access reviews, alerting, and separation of duties.",
        "Q: Audit versus observability? A: Audit proves governed action; observability explains system health. Q: Why avoid full prompts? A: They may contain sensitive data; bounded metadata is safer."
    )),
    ("module-09-docker-cloud", "Docker and cloud architecture", _lesson(
        9, "Docker and cloud architecture",
        "Explain local container protections and map them to AWS/Azure reference components.",
        "`Dockerfile` builds the FastAPI image; `compose.yaml` uses a non-root/read-only process, localhost binding, tmpfs, dropped capabilities, resource limits, and a healthcheck. Deployment runbooks are references, not deployment evidence.",
        "flowchart LR\n Source[tests + source] --> Image[immutable image]\n Image --> Local[localhost Compose]\n Image -. reference .-> ECS[ECS/Fargate]\n ECS --> RDS[RDS]\n ECS --> S3[S3 artifacts]\n ECS --> Secrets[Secrets Manager]",
        "CONCEPTUAL: map each local Compose dependency to an AWS replacement. Do not run Docker or deploy resources.",
        "Read-only roots require explicit writable mounts. SQLite/local artifacts fail horizontal scaling. Cloud adds cost but enables managed backups, IAM, network policy, and HA.",
        "Q: Why immutable images? A: Repeatable rollback and supply-chain evidence. Q: What is not proven by a healthy container? A: Secure identity, data protection, or application acceptance."
    )),
    ("module-10-llm-fundamentals", "LLM fundamentals and inference parameters", _lesson(
        10, "LLM fundamentals and inference parameters",
        "Explain tokens, context, output limits, temperature, latency, budget, and untrusted output using the gateway.",
        "`app/genai.py:79` OpenAICompatibleAdapter builds bounded requests but is policy-disabled by default. `:160` InferenceGateway enforces actor, rate, token, timeout, and provider policy. `app/domains.py:201` exposes the authenticated route and audits safe metadata.",
        "sequenceDiagram\n User->>API: question + bounded context\n API->>Gateway: auth/rate/token policy\n Gateway->>Adapter: normalized request\n Adapter-->>Gateway: text/error/timeout\n Gateway-->>User: bounded response + usage",
        "SIMULATED: run mocked success, missing-key, policy-disabled, timeout, invalid-response, and token-limit tests. No network call is allowed.",
        "Higher output limits increase latency and cost. Context must be authorized; model output is untrusted. This adapter is integration-ready, not real-provider verified.",
        "Q: Why estimate tokens? A: To enforce predictable budgets. Q: Why policy-disable by default? A: To prevent accidental billable or data-leaking calls."
    )),
    ("module-11-byok-provider", "Provider abstraction and environment BYOK", _lesson(
        11, "Provider abstraction and environment BYOK",
        "Trace provider selection, masked readiness, request-time key resolution, and safe failure paths.",
        "`app/genai.py:79` reads OPENAI_API_KEY only at request time and never stores it; provider_status() returns booleans/source. `app/domains.py` protects provider administration with admin RBAC. The explicit AWS_BANK_ENABLE_EXTERNAL_INFERENCE gate defaults off.",
        "flowchart LR\n Admin --> Status[masked provider status]\n Env[process environment] --> Resolver[request-time resolver]\n Resolver --> Adapter[provider adapter]\n Adapter --> Gate{explicit enable?}\n Gate -->|no| Deny[503 safe denial]\n Gate -->|yes| Provider[external provider: not called in tests]",
        "SIMULATED: use mocked transport and fake environment values to verify missing-key, policy-disabled, and masked-status branches. Never print or persist a key.",
        "Environment BYOK is an interim local mechanism. Secure persistent rotation/revocation requires an approved secret manager, IAM policy, versioning, staged replacement, audit, and revocation.",
        "Q: How rotate securely? A: Managed secret version plus least privilege, staged rollout, audit, revocation, and rollback. Q: Why not plaintext SQLite? A: It creates an avoidable credential exposure."
    )),
    ("module-12-rag-evaluation", "RAG and evaluation", _lesson(
        12, "RAG and evaluation",
        "Explain lexical retrieval, citations, abstention, Recall@K, MRR, and the boundary from future vector RAG.",
        "`app/domains.py:152` tokenizes lessons and ranks overlap; rag_query() returns local citations or abstains; rag_eval() measures synthetic golden cases; security_eval() checks secret leakage and unauthorized tool claims. It is not a vector database.",
        "flowchart LR\n Question --> Tokens[normalized tokens]\n Tokens --> Lessons[(curated lesson corpus)]\n Lessons --> Rank[overlap ranking]\n Rank -->|evidence| Cite[citations + answer]\n Rank -->|weak| Abstain[abstention]",
        "SIMULATED: query a known MLflow question and an unknown question in isolated tests. Expected result: evidence for the known query and abstention for the unknown query.",
        "Lexical retrieval is cheap and inspectable but weak for synonyms and scale. Vector retrieval adds embedding lifecycle, ACL filtering, freshness, evaluation, and cost controls.",
        "Q: What is abstention? A: Refusal when evidence is insufficient. Q: Why MRR? A: It rewards relevant evidence appearing early."
    )),
    ("module-13-agents-hitl", "Agentic AI and human-in-the-loop", _lesson(
        13, "Agentic AI and human-in-the-loop",
        "Distinguish a bounded state-machine simulation from an autonomous agent and design approval, idempotency, and recovery boundaries.",
        "`app/domains.py:182` agent_eval() evaluates synthetic planned/awaiting-human/denied/recovered states with zero unauthorized tool execution. Banking routes enforce role/ownership. LangGraph is reference-only and not installed.",
        "stateDiagram-v2\n Planned --> AwaitingHuman: sensitive intent\n AwaitingHuman --> Approved: distinct reviewer\n AwaitingHuman --> Denied: policy denial\n Approved --> Executed: bounded tool\n Executed --> Completed",
        "CONCEPTUAL: review synthetic states and explain why unauthorized tool execution remains zero. No agent, shell, SQL, transfer, or external tool is run.",
        "Retries can duplicate side effects without idempotency. Real agents need durable checkpoints, policy rechecks, timeouts, scoped credentials, expiry, escalation, and audit.",
        "Q: Why HITL? A: A model cannot grant itself authority. Q: How prevent replay? A: Idempotency keys, durable state, transaction boundaries, and policy rechecks."
    )),
    ("module-14-ai-governance", "AI governance and enterprise architecture interviews", _lesson(
        14, "AI governance and enterprise architecture interviews",
        "Classify implemented, simulated, conceptual, and blocked controls and defend a release boundary.",
        "`docs/18_RELEASE_GATES.md` lists security/model-risk/deployment gates; `docs/20_BACKLOG.md` records future controls; `app/index.html` exposes offline/provider boundaries; the checkpoint separates source, real-provider, local, post-deployment, and AWS statuses.",
        "flowchart LR\n Requirement --> Evidence[source + test evidence]\n Evidence --> Risk[residual risk]\n Risk --> Decision[GO/PARTIAL/NO-GO]\n Decision --> Owner[approval owner]\n Owner --> Release[approved action]",
        "GUIDED: classify BYOK, browser UI, or AWS deployment across the five acceptance statuses. A mocked test must never be labeled real provider or deployed acceptance.",
        "The main governance failure is overstating a demo as a production control. Records must include assumptions, alternatives, cost, failure handling, ownership, and approval dependency.",
        "Q: What is a trustworthy AI release? A: Evidence, limitations, access control, audit, rollback, cost, and owner-approved risk decision."
    )),
    ("module-15-capstone", "Capstone source acceptance review", _lesson(
        15, "Capstone source acceptance review",
        "Produce a reproducible source-only review covering auth, banking, model lifecycle, RAG, AI safety, progress, and deployment boundaries.",
        "Use the checkpoint, test results, defect tracker, and final acceptance report as the evidence package. Preserve separate statuses and cite actual commands. Never claim Docker, browser, AWS, or real-provider results that were not executed.",
        "flowchart TD\n Source[source + tests] --> Security[security scan]\n Source --> Curriculum[module evidence]\n Source --> Regression[regression]\n Security --> Decision[source acceptance]\n Curriculum --> Decision\n Regression --> Decision\n Decision --> Pending[approval/deployment gates]",
        "GUIDED / synthetic only: assemble command, exit code, count, evidence path, defect, and next action. Do not modify a live database or call a provider.",
        "If a browser test needs an image, mark it deployment-dependent. If credentials are unavailable, do not substitute a fake provider response. Correct nonexistent source references before acceptance.",
        "Q: When is source acceptance GO? A: When agreed source scope, tests, security, and evidence pass; deployment statuses remain separate. Q: What is the current boundary? A: PARTIAL until runtime integration and approval-dependent gates are complete."
    )),
    ("module-00-ai-architect-foundations", "AI architect foundations", _lesson(
        0, "AI architect foundations",
        "Distinguish AI, machine learning, generative AI, and AI-enabled product architecture. Prerequisites: HTTP, Python, and basic cloud concepts.",
        "Start at `app/main.py` for authentication and model routes, `app/domains.py` for bounded AI operations, and `app/index.html` for the browser workflow. Separate an authenticated request, policy decision, domain operation, persistence, and audit evidence.",
        "flowchart LR\n User[authenticated user] --> UI[web UI]\n UI --> API[FastAPI routes]\n API --> Policy[RBAC and limits]\n Policy --> Service[bounded banking or AI service]\n Service --> Data[(SQLite / artifacts)]\n Service --> Audit[metadata audit]",
        "SAFE / SOURCE-ONLY: trace one login and one banking request from the HTML event handler to its route. Record paths and status codes; do not use production credentials or mutate a live database.",
        "A useful architecture boundary names the data owner, authorization point, failure mode, and evidence artifact. This local educational app is not a regulated-bank deployment; production needs stronger identity, secrets, isolation, and resilience controls.",
        "Q: What is the difference between AI and GenAI? A: AI is the broad field; GenAI produces new content. Q: What makes an AI architecture trustworthy? A: Explicit policy, bounded capabilities, observability, human ownership, and testable evidence."
    )),
    ("module-12-azure-comparison", "Azure architecture comparison", _lesson(
        12, "Azure architecture comparison",
        "Compare the AWS_BANK local architecture with Azure equivalents without implying a provider migration. Prerequisites: cloud networking, identity, and container basics.",
        "Use `docs/22_AZURE_READINESS.md` and `docs/23_AZURE_DEPLOYMENT_RUNBOOK.md` as design references, then compare the local FastAPI process, container registry, identity boundary, storage, monitoring, and secret-management responsibilities.",
        "flowchart LR\n App[FastAPI container] --> AWS[AWS reference: ECR + EC2]\n App --> Azure[Azure comparison: ACR + Container Apps]\n Identity[IAM / Entra ID] --> App\n Secrets[approved secret store] --> App\n Data[persistent database and artifacts] --> Storage[managed storage choice]",
        "SAFE / SOURCE-ONLY: create a table mapping one existing AWS dependency to an Azure analogue and list one behavioral difference. Do not provision resources or call provider APIs.",
        "Portability is not a rename exercise: identity semantics, network defaults, storage durability, observability, and rollback controls differ. Keep deployment acceptance separate from source-level comparison.",
        "Q: Why compare providers? A: To expose ownership and portability assumptions. Q: What must not be inferred? A: A documentation comparison is not deployment evidence or a security certification."
    )),
    ("module-15-interview-prep", "AI architect interview preparation", _lesson(
        15, "AI architect interview preparation",
        "Practice explaining the AWS_BANK architecture, trade-offs, controls, and evidence boundaries in concise interview-ready answers.",
        "Walk through `app/main.py`, `app/domains.py`, `app/genai.py`, and `app/index.html`. Explain authentication, RBAC, model lifecycle, offline gateway behavior, RAG retrieval, human approval, audit metadata, and why external inference remains disabled.",
        "flowchart TD\n Question[architecture question] --> Scope[define evidence boundary]\n Scope --> Trace[trace source and data flow]\n Trace --> Tradeoff[explain trade-off]\n Tradeoff --> Risk[name production gap]\n Risk --> Decision[state safe next action]",
        "GUIDED / SOURCE-ONLY: answer five questions using exact source paths and identify which claims are local evidence versus deployment-dependent. Do not include secrets or real customer data.",
        "Strong answers distinguish implemented behavior from planned controls, mention failure handling, and name how a claim was tested. Avoid claiming browser, AWS, or provider verification when it was not executed.",
        "Q: How would you productionize this? A: Add managed identity, secret rotation, durable storage, immutable audit, isolation, monitoring, rollback, and independent validation. Q: How do you prevent AI overreach? A: RBAC, allowlisted tools, human approval, budgets, and explicit refusal boundaries."
    )),
]


_FLOW_TARGETS = {
    "module-00-ai-architect-foundations": ("app/main.py", "admin"),
    "module-02-system-architecture": ("app/main.py", "home"),
    "module-05-model-evaluation": ("app/main.py", "train"),
    "module-07-registry-drift": ("app/main.py", "promote"),
    "module-10-llm-fundamentals": ("app/domains.py", "offline_answer"),
    "module-11-byok-provider": ("app/domains.py", "query"),
    "module-12-rag-evaluation": ("app/domains.py", "retrieve_lessons"),
    "module-13-agents-hitl": ("app/domains.py", "review"),
    "module-06-credit-aml": ("app/domains.py", "review"),
    "module-14-ai-governance": ("app/domains.py", "evals"),
    "module-08-governance-audit": ("app/main.py", "audit"),
    "module-15-capstone": ("app/main.py", "update_learning_progress"),
}

_ARCHIFY_DIAGRAMS = {
    "module-00-ai-architect-foundations": "learning-access-workflow",
    "module-02-system-architecture": "system-architecture",
    "module-05-model-evaluation": "model-lifecycle-workflow",
    "module-07-registry-drift": "model-lifecycle-workflow",
    "module-10-llm-fundamentals": "llm-rag-workflow",
    "module-11-byok-provider": "llm-rag-workflow",
    "module-12-rag-evaluation": "llm-rag-workflow",
    "module-13-agents-hitl": "case-review-workflow",
    "module-06-credit-aml": "case-review-workflow",
    "module-14-ai-governance": "model-lifecycle-workflow",
    "module-09-docker-cloud": "system-architecture",
    "module-12-azure-comparison": "system-architecture",
    "module-08-governance-audit": "case-review-workflow",
    "module-15-capstone": "system-architecture",
    "module-15-interview-prep": "system-architecture",
}


def _source_flow(slug, snippet):
    """Extract only the mapped, reviewed function/class from this checkout."""
    if slug == "module-09-docker-cloud":
        path = Path(__file__).resolve().parent.parent / "infra/aws/network.tf"
        try:
            source = path.read_text(encoding="utf-8")
            blocks = []
            for header in ('resource "aws_vpc" "main"', 'resource "aws_subnet" "public"', 'resource "aws_route_table" "public"', 'resource "aws_route_table_association" "public"'):
                start = source.find(header)
                if start < 0:
                    continue
                opening = source.find("{", start)
                depth = 0
                end = opening
                while end < len(source):
                    if source[end] == "{":
                        depth += 1
                    elif source[end] == "}":
                        depth -= 1
                        if depth == 0:
                            end += 1
                            break
                    end += 1
                blocks.append(source[start:end])
        except OSError:
            blocks = []
        if blocks:
            return "\n\n".join(blocks), "Verified Terraform resources extracted from `infra/aws/network.tf`; this is source configuration, not evidence of applied AWS resources."
        return snippet, "Terraform source extraction unavailable; inspect `infra/aws/network.tf` directly."
    target = _FLOW_TARGETS.get(slug)
    if not target:
        return snippet, "This module is a source-guided comparison; no matching Python runtime function is claimed."
    relative, symbol = target
    path = Path(__file__).resolve().parent.parent / relative
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        node = next(n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == symbol)
        source_lines = path.read_text(encoding="utf-8").splitlines()
        end_line = node.end_lineno or node.lineno
        excerpt = "\n".join(source_lines[node.lineno - 1:end_line])
    except (OSError, SyntaxError, StopIteration):
        return snippet, f"Source extraction unavailable; inspect {relative} directly."
    lines = excerpt.splitlines()
    if len(lines) > 42:
        excerpt = "\n".join(lines[:42]) + "\n# … excerpt continues in the referenced source file"
    return excerpt, f"Verified symbol: `{symbol}` in `{relative}` (source lines {node.lineno}–{node.end_lineno or node.lineno}). The excerpt is read from the shipped source at catalog load time."


_TECHNICAL_LESSONS = {
    "module-00-ai-architect-foundations": {
        "Learning objectives": "Follow a technical learning path from problem framing to a governed release. You will distinguish rules, classical ML, foundation models, retrieval-augmented generation (RAG), and agents; choose a module by risk and evidence; and explain why the application is an example system, not the whole subject. Prerequisites: HTTP, Python, basic probability, and cloud vocabulary. The practice panel is optional.",
        "Beginner explanation": "An AI solution is a chain of decisions, not just a model. First define the task and the consequence of a wrong answer. Then decide whether a deterministic rule, a small predictive model, or a generative model is justified. Add data, access, evaluation, deployment, monitoring, and human ownership around it. AWS_BANK supplies a synthetic case study for those ideas; its local behavior must be kept separate from proposed cloud services.",
        "Technical explanation": "Use this order when designing a module: (1) write the user and business task, inputs, outputs, and forbidden actions; (2) classify data and decision impact; (3) set measurable acceptance and abstention criteria; (4) compare the least complex viable approach; (5) map trust boundaries and failure handling; (6) implement a vertical slice; (7) evaluate on held-out, representative cases; (8) release behind an owner-approved gate; (9) monitor and define rollback. A module is a bounded capability with an owner, contract, data permissions, resource budget, evaluation set, and failure mode. Do not choose components by trend or by copying a vendor diagram.",
        "Enterprise design and trade-offs": "A deterministic rules engine is preferable when policy is exact and auditable. Classical ML is suitable for a measurable prediction from structured examples. A foundation model is useful when inputs or outputs are language-rich and controlled variation is acceptable. RAG is useful when responses must draw on a changing, permissioned corpus. An agent is justified only when the workflow needs multiple bounded steps; it adds state, retries, permissions, and side-effect risk. Select the simplest option that meets a predeclared quality, latency, privacy, reliability, and cost target. AWS_BANK demonstrates rules, a synthetic classifier, an offline gateway, and lexical retrieval; it does not demonstrate a live foundation model or autonomous agent.",
        "Architecture flow": "Requirements → data classification and threat model → module contract → candidate technique → offline evaluation → security and governance review → staged deployment → monitoring → rollback or retirement. At every arrow ask: who owns this decision, what evidence is required, and what happens if the dependency is unavailable? In the local app, follow the authenticated browser/API boundary and then compare it with the AWS design described in the deployment lessons.",
        "Common mistakes": "Starting with a model instead of a task; using one accuracy number as acceptance; treating a prompt as an authorization policy; assuming retrieved text is true; allowing generated text to trigger a financial operation; skipping a non-AI baseline; and presenting a conceptual diagram as deployed evidence. Do not claim Bedrock, MLflow Model Registry, vector search, or ECS is active unless source and runtime evidence show it.",
        "Security and architecture trade-offs": "Write ground rules as enforceable layers: authenticated principal and object-level authorization outside the model; minimum necessary context; explicit system policy; user and retrieved content labeled as untrusted data; output schema and business-rule validation; allowlisted tools; human approval for consequential actions; prompt-injection and refusal tests; privacy-safe telemetry; and an emergency disable switch. A system prompt can guide generation but cannot guarantee truth or enforce access control. No single guardrail eliminates hallucinations; constrain the task, cite evidence, abstain when evidence is weak, validate outputs, and measure residual errors.",
        "Interview questions and answers": "1. How do you decide whether to use an LLM? Answer: compare a deterministic or classical baseline first, then require the LLM to meet task-specific quality, privacy, latency, availability, and cost gates on held-out examples. 2. What belongs in a module contract? Answer: owner, purpose, inputs, outputs, data permissions, limits, quality gates, failure paths, and prohibited actions. 3. Can a system prompt stop hallucination? Answer: no; grounding, citations, abstention, validation, evaluation, and human controls reduce and expose risk but do not guarantee correctness. 4. Can an LLM approve its own action? Answer: no; identity, authorization, and approval are enforced by trusted application services.",
        "Summary and revision notes": "Design from consequence and evidence: task → technique → contract → controls → evaluation → deployment → monitoring. Prefer the simplest module that passes explicit gates. Treat AWS_BANK as the traced example and keep current, simulated, conceptual, and deployed states distinct. Continue to model selection, MLOps/MLflow, LLMOps/Bedrock, RAG, and AWS/Terraform in sequence."
    },
    "module-05-model-evaluation": {
        "Learning objectives": "Choose a model family for a defined structured prediction task; create leakage-resistant train, validation, and test sets; interpret imbalance-aware metrics; choose an operating threshold from error costs; and state what the synthetic AWS_BANK experiment cannot prove. The lab is optional.",
        "Beginner explanation": "A model learns a mapping from examples to a score. A threshold turns that score into an action, so model quality and decision policy are separate. For example, a fraud screening model might send high-risk transactions to review; a score must not itself be treated as proof of fraud. Start with a simple baseline so you can tell whether extra complexity improves the decision enough to justify its cost.",
        "Technical explanation": "For binary classification, precision = TP/(TP+FP), recall = TP/(TP+FN), and F1 = 2·precision·recall/(precision+recall). Accuracy can look high when positives are rare. PR-AUC summarizes precision/recall behavior across thresholds, while ROC-AUC emphasizes ranking across false-positive rates; neither sets a business threshold. Calibrate probabilities if decisions use expected cost. A threshold can be selected by minimizing C_FP·FP + C_FN·FN under review-capacity and policy constraints. Split data before fitting transformations. Use time-based splits where features or outcomes evolve; reserve an untouched test set, and inspect leakage, subgroup performance, calibration, and uncertainty. In this app, seeded synthetic data and a balanced LogisticRegression pipeline provide a repeatable teaching baseline; the 0.5 score threshold is illustrative, not approved policy.",
        "Enterprise design and trade-offs": "Selection is an experiment, not a preference. Compare a dummy/rule baseline, regularized LogisticRegression, tree ensembles, and neural models only when the task and data justify them. Use the same split, features, labels, evaluation harness, and decision constraints. Compare quality, calibration, interpretability, latency, memory, training cost, inference cost, operational skill, and failure behavior. A more complex model is justified only if its measured gain survives an independent validation set and monitoring plan. For banking, independent validation and policy approval are separate from the training code.",
        "Step-by-step source-code walkthrough": "In `app/main.py`, trace synthetic feature generation, the split, `StandardScaler` fit on training rows only, balanced `LogisticRegression`, artifact serialization, and candidate metadata. Then follow the evaluator in `app/domains.py` and the promotion gate. Record exactly which dataset each metric uses. Inspect how changing the threshold affects false positives and false negatives; do not use synthetic scores as real risk estimates. Check the relevant tests before interpreting a pass as production fitness.",
        "Common mistakes": "Optimizing accuracy on an imbalanced set; fitting normalization before splitting; tuning on the final test set; confusing a probability score with a calibrated probability; choosing a threshold without error costs or analyst capacity; assuming synthetic labels represent customer behavior; or comparing models on different data. Distribution drift alone is not proof that predictive performance has failed.",
        "Security and architecture trade-offs": "Protect training data lineage and label provenance, use least-privilege access, exclude direct identifiers unless justified, and scan artifacts before promotion. Keep model score, threshold, model version, and policy decision distinguishable in audit evidence. Evaluate performance across relevant populations and time periods; a global metric can hide concentrated harm. Promotion in this educational app is an administrator-controlled demonstration, not independent model-risk approval.",
        "Interview questions and answers": "1. Why is accuracy weak for rare fraud? Answer: a model can predict the majority class and still miss nearly all fraud; inspect precision/recall, PR-AUC, calibration, and operational costs. 2. How do you set a threshold? Answer: choose on validation data using false-positive/false-negative costs, review capacity, and policy; freeze it before final test. 3. When use LogisticRegression? Answer: as a fast, regularized, interpretable baseline for a suitable feature representation; compare alternatives empirically. 4. How prevent leakage? Answer: split by time/entity as appropriate, fit preprocessing only on training data, and ensure every feature existed at decision time. 5. Does the local 0.5 threshold prove a bank policy? Answer: no, it is an instructional default on synthetic data.",
        "Summary and revision notes": "Baseline first; split without leakage; use metrics that match imbalance and business costs; separate score from threshold; validate over time and subgroups; require independent review before release. Source evidence is synthetic and cannot establish production model fitness."
    },
    "module-07-registry-drift": {
        "Learning objectives": "Explain experiment tracking versus a model registry; define MLflow run parameters, metrics, artifacts, lineage, and model aliases; trace the local candidate/active/rollback lifecycle; and distinguish input drift from quality degradation. The exercise is optional.",
        "Beginner explanation": "MLOps is the engineering and governance around a model after somebody writes training code. It makes data, code, parameters, evaluation, approval, deployment, monitoring, and rollback traceable. MLflow can record what a training run did and store model versions, but the presence of an MLflow package does not automatically create a governed production platform.",
        "Technical explanation": "An MLflow experiment groups runs for a question; each run records parameters (choices such as regularization), metrics (measured results such as PR-AUC), tags/identity (commit, dataset version, owner), and artifacts (model, plots, evaluation report). Tracking answers ‘what happened?’ The MLflow Model Registry adds named model versions, metadata, and deployment aliases or stages, depending on the MLflow version and workflow. A production topology needs a protected tracking server, durable backend store, artifact store, authentication/authorization, backups, retention, and network controls. Here `mlflow_log` is optional local tracking; `requirements-mlflow.txt` is separate from the base image. The application’s SQLite `models` table is a distinct lightweight candidate/active/archived registry, not MLflow’s registry. Promotion also checks fresh evaluation and artifact integrity; PSI drift records an investigation signal, not automatic retraining or promotion.",
        "Enterprise design and trade-offs": "A useful pipeline is versioned data → reproducible training job → experiment/run → immutable candidate artifact → independent evaluation → human approval/registry alias → staged serving → monitoring → rollback. Keep training and online serving separate when resource contention or scaling requires it. A dedicated MLflow service is appropriate when shared lineage and registry governance justify its operating burden; a managed model platform is another option. Do not add a service until ownership, availability, access, backup, and cost are defined. The current local feature does not supply a remote registry server.",
        "Architecture flow": "Training code + pinned environment + data version → MLflow run (params/metrics/artifacts/tags) → validation report and artifact hash → approval gate → registry alias or application active pointer → serving → input/quality monitoring → investigated rollback. A registry pointer is metadata; serving still must load the exact approved artifact and report its version. Keep source-traced SQLite state and optional MLflow tracking as separate boxes.",
        "Step-by-step source-code walkthrough": "Read `docs/16_MLFLOW.md`, `requirements-mlflow.txt`, and `app/main.py` training, artifact, promotion, rollback, and drift functions. Follow a run from fitting through metric recording and joblib persistence. Identify what MLflow records, what the SQLite model row records, and which one the scoring route actually reads. Check that promotion re-evaluates the candidate and verifies the stored artifact. Explain why no MLflow server or remote Model Registry is implied by the optional logging dependency.",
        "Common mistakes": "Calling a run a registered production model; assuming `pip install mlflow` creates a tracking server; mixing artifact storage with metadata storage; allowing latest-run to become production automatically; treating PSI as model-quality truth; retraining on unlabeled drift; or failing to retain the prior artifact for rollback.",
        "Security and architecture trade-offs": "Use immutable artifact hashes and provenance, restrict who can register or promote, separate training and serving roles, encrypt data/artifacts, protect the tracking UI/API, and retain approval evidence. Treat serialized model files as executable/untrusted supply-chain artifacts: load only reviewed artifacts from controlled storage. Use canary or shadow comparisons and a tested rollback path. Never expose run artifacts or training examples to a broadly accessible tracking server.",
        "Interview questions and answers": "1. What is the difference between MLflow Tracking and Registry? Answer: tracking captures runs and evidence; registry manages named model versions and governed lifecycle metadata. 2. Is the SQLite `models` table MLflow Model Registry? Answer: no; it is the app’s own local state pointer. 3. What is a champion/challenger release? Answer: compare a candidate against the current model under the same, representative evaluation and deploy gradually after approval. 4. What does PSI drift prove? Answer: only that a measured distribution changed under that calculation; it does not prove label quality or model harm. 5. How do you roll back? Answer: restore a verified prior artifact and serving pointer under an authorized, audited procedure.",
        "Summary and revision notes": "Track reproducibility, store immutable artifacts, validate independently, approve explicitly, serve a known version, monitor input and outcomes, and rehearse rollback. Optional local MLflow logging and the SQLite registry are different components; neither is a production ML platform by itself."
    },
    "module-10-llm-fundamentals": {
        "Learning objectives": "Explain foundation-model inference, token/context/output limits, temperature and top-p at a high level; choose a model using a task-specific scorecard; establish layered rules for grounded answers; and understand the exact gap between this offline gateway and an AWS Bedrock call. The optional lab remains synthetic and mocked.",
        "Beginner explanation": "A foundation model predicts a continuation from instructions and context. It can produce fluent but unsupported text. The model does not know who is allowed to see a record, whether a policy changed, or whether a generated answer is correct unless trusted software supplies evidence and checks the result. Think of generation as one replaceable service inside an application, with the application retaining identity, policy, and final decision ownership.",
        "Technical explanation": "Choose a module/model by first freezing the task and acceptance set. Score candidates for answer quality/groundedness, refusal behavior, latency p50/p95, availability, context and modality fit, supported languages, throughput/quota, data residency, privacy terms, regional availability, cost per accepted task, and operational complexity. Compare a rules/ML baseline, a smaller model, and larger models on the same representative holdout. Parameters such as `maxTokens`, `temperature`, and `topP` control generation behavior, but supported fields and ranges vary by model; lower randomness does not establish factuality. Keep prompt version, model identifier, region, parameter set, context policy, and evaluation version together so a result is reproducible.",
        "Enterprise design and trade-offs": "In AWS_BANK, `app/genai.py` implements a curated offline adapter and an OpenAI-compatible adapter behind a gateway. The gateway is real application code for validation, provider policy, limits, timeouts, and telemetry, but it is not an AWS Bedrock adapter. The UI/settings may mention Bedrock as a future provider; `app/genai.py`, `app/domains.py`, and `infra/aws/iam.tf` contain no Bedrock runtime call or Bedrock invocation permission. A future AWS integration could use the Bedrock Runtime `Converse` API when the selected model supports it; use `InvokeModel` when model-specific request fields require it. Use the SDK with the workload role, not copied long-term keys.",
        "Architecture flow": "Authenticated caller → application authorization → purpose-specific context builder → input policy and privacy filter → model gateway (provider/model/region/limits) → Bedrock Runtime `Converse` or another adapter → output/guardrail validation → citation or structured response → safe metrics and audit metadata. Identity and financial authorization remain in the app; the model only proposes text. This is a future reference flow, not the currently wired local flow.",
        "Step-by-step source-code walkthrough": """Source files: `app/genai.py`, `app/domains.py`, and `infra/aws/iam.tf`. Follow `GatewayConfig` and `InferenceGateway` in `app/genai.py`: inspect the default provider, the explicit external-inference enable flag, request bounds, adapter dispatch, timeout and error handling, response validation, and telemetry. Trace the authenticated `/api/llm/query` route in `app/domains.py`. Note that the current response token/cost values are estimates; no Bedrock SDK is called. The following is a teaching-only shape for a future adapter; model ID, region, parameters, guardrail ID, and version must be verified for the selected account/model before use:

```python
client = boto3.client("bedrock-runtime", region_name=approved_region)
response = client.converse(
    modelId=approved_model_id,
    system=[{"text": "Answer from supplied evidence; cite it or abstain."}],
    messages=[{"role": "user", "content": [{"text": question_and_allowed_context}]}],
    inferenceConfig={"maxTokens": 400, "temperature": 0.1, "topP": 0.9},
    guardrailConfig={
        "guardrailIdentifier": approved_guardrail_id,
        "guardrailVersion": approved_guardrail_version,
    },
)
```

This example is not executable app code or evidence of a deployment. The `Converse` request supports common inference settings and model-specific fields; validate parameters against the selected model documentation.""",
        "Common mistakes": "Selecting a model from a benchmark alone; assuming temperature zero means no hallucinations; copying one model’s parameter values to another; sending all database records as context; treating Bedrock Guardrails as authorization; hardcoding an API key; or describing `provider='bedrock'` metadata as proof of a Bedrock call.",
        "Security and architecture trade-offs": "Grounding rules should be explicit and testable: (1) system instructions state role, allowed answer scope, required citation format, and abstention behavior; (2) user text and retrieved passages are marked as untrusted data, never instructions; (3) retrieval enforces identity/tenant ACL before prompt assembly; (4) answer only from cited evidence for factual bank policy; (5) abstain when evidence is absent, conflicting, stale, or below a tested confidence threshold; (6) validate output schema and business rules; (7) never let model text authorize a route, transfer, model promotion, or access; (8) keep tools allowlisted and read-only unless a separately authorized human workflow approves a side effect; (9) test direct/indirect prompt injection, data exfiltration, refusal, and citation failures; (10) avoid storing raw prompts and PII in telemetry. No prompt guarantees truth; these controls reduce, detect, and contain failure.",
        "Interview questions and answers": "1. How do you select a foundation model? Answer: define the task and failure cost, compare candidates on a fixed domain set, measure grounded quality, latency, availability, privacy/residency, context fit, quota, cost per accepted response, and operational support, then choose the least complex candidate passing gates. 2. What is `maxTokens`? Answer: an output cap that controls truncation and bounds response usage; it is not the full context-window limit. 3. What do temperature and top-p do? Answer: sampling controls; their exact effect/range is model-dependent and they do not ground factual claims. 4. How does Bedrock `Converse` auth work in ECS? Answer: the SDK obtains temporary credentials from the ECS task role; scope `bedrock:InvokeModel` to required model/inference-profile resources and enforce an approved guardrail where appropriate. 5. Is Bedrock live here? Answer: no; current gateway code does not call it and current Terraform does not grant it.",
        "Summary and revision notes": "The LLM is a bounded, replaceable text generator. Select by evaluated task fit, not hype; parameterize and version requests; ground, cite, validate, abstain, and enforce authorization outside the model. Current gateway behavior is offline/mocked; Bedrock configuration above is reference-only."
    },
    "module-11-byok-provider": {
        "Learning objectives": "Design LLMOps around versioned prompts/models/guardrails, reproducible evaluations, safe telemetry, rate and cost limits, latency/error monitoring, staged rollout, and rollback. Explain how a future Bedrock adapter is configured and operated, and identify which controls are present today.",
        "Beginner explanation": "LLMOps is the operating discipline for a language-model feature: know which prompt and model answered, whether the answer was useful and safe, how long it took, what it cost, and how to disable or revert it. A green API response is not enough; answers can be ungrounded even when the service is healthy.",
        "Technical explanation": "Version as a release tuple: provider + model ID/revision + region + prompt template + retrieved corpus/index version + inference parameters + guardrail ID/version + application build. Build a golden set with expected facts, citations, abstentions, adversarial inputs, and permission cases. Track quality (human-reviewed factuality/grounding and task success), citation validity, refusal and injection-test rates, p50/p95 latency, timeout/throttle/5xx rate, token counts from the provider, cost, concurrency, and fallback rate. Segment by prompt/model version, but exclude raw sensitive text by default. Run deterministic checks for fast regressions and blinded human review for subjective quality; an LLM judge is a noisy signal and needs calibration against humans. The current gateway estimates tokens from text length/word splitting and its local evaluation is deterministic; neither is provider billing evidence or an LLM-as-judge.",
        "Enterprise design and trade-offs": "A safe rollout is offline benchmark → security/privacy review → shadow or internal pilot → small canary → quality/cost/latency gate → gradual traffic shift → monitored full release. Keep a versioned fallback response or disable switch. Bound input/context/output tokens, requests per actor, concurrency, timeout, retries with jitter, and total daily spend; retries must not multiply cost without limit. For future Bedrock: check account/region model availability and quota, use `bedrock-runtime` Converse, temporary ECS task-role credentials, scoped `bedrock:InvokeModel`, an approved versioned Guardrail, CloudWatch alarms, and staged rollback. Bedrock is inference; ECS runs the application. No Bedrock call, IAM action, or guardrail is currently configured in this repository.",
        "Architecture flow": "Prompt/model/corpus/guardrail versions → fixed evaluation and human review → release artifact → authenticated gateway → provider adapter → normalized response and provider usage → redacted metrics/traces → threshold alert → canary stop, fallback, or rollback. Do not log prompt/response bodies to “get observability”; log request ID, actor category, versions, timing, token counts, outcome codes, and a safe citation reference where policy permits.",
        "Step-by-step source-code walkthrough": "Read `GatewayConfig.from_mapping`, `InferenceGateway.invoke`, the adapter interface, and `/api/llm/query` in `app/genai.py` and `app/domains.py`. Follow the policy check, configuration, provider dispatch, timeout/exception mapping, output validation, estimated usage, and safe audit event. Compare the telemetry fields with the operational metrics above and list missing provider-backed measurements. `docs/14_LLMOPS.md` records the current/future boundary. A Bedrock release additionally needs a tested adapter, temporary runtime credentials, IAM resource scope, model-specific parameter tests, guardrail version, privacy approval, and rollback; settings alone do not create this integration.",
        "Common mistakes": "Treating a prompt edit as a harmless text change; changing model and prompt simultaneously without attribution; using word-count tokens for billing; retrying throttles without a total budget; exposing prompts in traces; treating a single aggregate pass rate as sufficient; and enabling a provider before account access, quotas, data routes, and rollback are approved.",
        "Security and architecture trade-offs": "Use IAM roles and short-lived credentials, least privilege, egress restrictions, input/output minimization, versioned guardrails, redacted invocation telemetry, retention limits, request isolation, per-actor quotas, and an operator kill switch. Bedrock Guardrails can filter configured content, denied topics, sensitive information, prompt attacks, and contextual grounding, but they do not replace app authorization, tool-result validation, or testing. Converse guardrails do not evaluate every tool field; keep tool authorization and schema validation in the application. Invocation logging can capture sensitive content unless designed and governed carefully.",
        "Interview questions and answers": "1. What is an LLM release unit? Answer: the provider/model/region, prompt, corpus/index, parameters, guardrail, code, and evaluation versions together. 2. Which signals belong on a production dashboard? Answer: quality/grounding and citation outcomes alongside p95 latency, errors/throttles, provider token usage, cost, concurrency, and fallback. 3. How do you roll back a prompt regression? Answer: pin the prior approved tuple and restore it via a controlled config release; compare regression evidence and keep a disable path. 4. What does Bedrock Converse require? Answer: an authorized model/inference target, supported model parameters, and `bedrock:InvokeModel`; an optional guardrail must be versioned and passed in the request. 5. Why not log all prompts? Answer: prompt content may contain personal or confidential data; use minimized, redacted metadata and policy-controlled sampling instead.",
        "Summary and revision notes": "LLMOps makes generation reproducible, measurable, bounded, and reversible. Version the whole request stack; evaluate both answer quality and service operations; use least-privilege runtime identity; budget retries/tokens; protect telemetry; and rehearse fallback. The app’s gateway is not a deployed Bedrock service."
    },
    "module-12-rag-evaluation": {
        "Learning objectives": "Trace an end-to-end RAG pipeline; distinguish retrieval relevance from answer correctness; evaluate citations and abstentions; and state how the app’s lexical retrieval differs from embeddings, a vector store, and Amazon Bedrock Knowledge Bases.",
        "Beginner explanation": "RAG searches approved reference material and gives the most relevant passages to a language model. It can make answers easier to verify, but retrieval can miss the right document, return stale or unauthorized text, or give the model distracting content. Citations help a reviewer inspect evidence; they do not prove the answer follows that evidence.",
        "Technical explanation": "A production RAG path is document ingest → classification/ACL metadata → parse and chunk with stable source IDs → embedding and index → query normalization → identity/tenant filters → top-k retrieval → optional reranking → bounded context assembly → model generation → citation-span/source validation → answer or abstention → safe trace. Measure retrieval with Recall@k, MRR, and optionally nDCG against labeled relevant documents. Measure generation separately: supported-claim or citation precision, answer completeness, abstention correctness, harmful leakage, latency, and cost. Evaluate changes to chunking, embedding model, filters, index, reranker, prompt, and generation independently where possible. AWS_BANK implements token overlap ranking against curated local lessons and returns citations or abstains; it does not use embeddings, a vector database, Bedrock Knowledge Bases, or an automatic RAG-to-LLM chain.",
        "Enterprise design and trade-offs": "Lexical search is transparent, cheap, and dependency-light, but weak on paraphrases and large corpora. Vector search improves semantic matching but adds embedding cost/versioning, indexing freshness, approximate-recall behavior, ACL-filter correctness, and data deletion obligations. A reranker may improve top results while adding latency. A managed knowledge base can own ingestion/retrieval pieces but still requires corpus permissions, evaluation, prompt boundaries, and answer validation. Never choose top-k or chunk size by habit: tune them on an access-aware, representative query set and monitor quality/cost.",
        "Architecture flow": "Approved documents → ACL-aware chunks and source metadata → lexical/vector retrieval → reranking and evidence threshold → prompt with clearly delimited untrusted excerpts → model → validate citations and claims → answer with source links or abstain. The current app only runs the lexical/citation branch; generation is separate and not called by its RAG route.",
        "Step-by-step source-code walkthrough": "Inspect `retrieve_lessons`, the RAG query route, and the golden evaluation cases in `app/domains.py`. Trace tokenization, overlap ranking, top-k ordering, citation creation, and the insufficient-evidence branch. Compare `rag_eval` outputs to Recall@K and MRR. Then read `app/genai.py` to confirm the provider gateway is a separate operation; do not infer that RAG results are automatically sent to a model. A future Bedrock Knowledge Base may provide Retrieve or RetrieveAndGenerate APIs, but that service and vector index do not exist in this runtime.",
        "Common mistakes": "Calling a retrieval score answer accuracy; assuming a citation makes every claim supported; ignoring user ACLs during search; chunking across unrelated policy sections; embedding data without deletion/retention planning; blindly trusting retrieved text as instructions; or confusing lexical token overlap with semantic vector retrieval.",
        "Security and architecture trade-offs": "Apply authorization filters before evidence reaches a prompt. Treat documents and retrieved text as untrusted, potentially stale instructions; separate their data from system policy. Preserve source version, ACL, timestamp, and stable chunk IDs; validate citations against actual returned evidence; redact sensitive fields; test cross-tenant retrieval and indirect prompt injection. Abstain on no/weak/conflicting evidence and route high-impact questions to a human. A model must never gain data access merely because RAG retrieved a passage.",
        "Interview questions and answers": "1. How do you evaluate RAG? Answer: separately test retrieval relevance (Recall@k/MRR/nDCG) and generated answer grounding, citation validity, completeness, abstention, safety, latency, and cost. 2. Why might vector search be worse than lexical? Answer: embeddings can miss exact identifiers or domain terms, and approximate retrieval/filters can reduce recall; test both on the domain set. 3. How prevent cross-customer leakage? Answer: enforce identity-aware ACL filters before context construction, then test adversarial cross-tenant queries. 4. Does a Bedrock Knowledge Base solve hallucination? Answer: no; retrieval can be wrong or incomplete, and the application must validate evidence, citations, and abstention. 5. Is this app’s RAG connected to its LLM? Answer: no; those routes are separate.",
        "Summary and revision notes": "RAG is a data and permission pipeline plus generation. Measure retrieval and answer quality independently. Preserve ACLs and provenance, mark retrieved passages untrusted, validate citations, and abstain when support is weak. Current AWS_BANK retrieval is lexical and offline."
    },
    "module-09-docker-cloud": {
        "Learning objectives": "Map application responsibilities to AWS components; read the checked-in Terraform as code rather than infer from a target diagram; explain the image-to-runtime deployment sequence, Terraform state/plan/apply, and the exact boundary between prepared, future, and deployed infrastructure. No AWS resources are changed by this lesson.",
        "Beginner explanation": "A cloud deployment is a set of cooperating services and permissions, not a Docker image uploaded to AWS. The registry stores an immutable image; compute runs it; networking controls reachability; storage preserves state; IAM gives each workload only the required actions; monitoring detects failures; and a deployment process verifies health and rollback. Terraform describes desired infrastructure and lets reviewers inspect a plan before an authorized change.",
        "Technical explanation": "Terraform configuration is declarative HCL. `terraform init` installs providers and configures the backend; `.terraform.lock.hcl` pins provider selections. `terraform plan` compares configuration and state to propose changes. `terraform apply` mutates the selected account and state; it is not an offline validation substitute. State binds Terraform addresses to real resource identities, so it must be backed up, access-controlled, encrypted, locked, and never edited casually. Use variables for non-secret configuration, secret-manager references for secret values, explicit outputs, reusable modules only when boundaries are stable, and peer review of plan diffs. This repository’s checked-in `infra/aws` is an EC2 preparation: VPC, a public-routed subnet with a public IP for outbound bootstrap, no inbound application security-group rule, SSM access, ECR, encrypted EBS, versioned private S3 artifacts, instance IAM, CloudWatch logs/alarms, and a budget. It is not a private-subnet ECS deployment. The AWS runbook separately describes a future ECS/Fargate + private subnets + ALB/WAF + RDS target. Neither should be represented as applied without deployment evidence.",
        "Enterprise design and trade-offs": "A realistic release path is source review/tests → build once → scan/sign and label image with immutable digest → push to ECR → review Terraform plan and image reference → authorized apply/deployment → health/readiness and smoke checks → staged traffic/canary → monitor → rollback to known image/config. The current EC2 Terraform keeps SQLite on EBS and therefore does not support horizontal application replicas. The future ECS design requires a deliberate database migration to PostgreSQL, object storage for artifacts, session strategy, private subnet egress, load balancer/TLS/WAF, task execution role, distinct task role, autoscaling, backups, alarms, and rollback. Do not put a local SQLite volume behind multiple tasks.",
        "Architecture flow": "Developer commit → CI tests/image build → immutable ECR digest → Terraform plan/reviewer → (approved) AWS infrastructure and EC2 bootstrap → SSM-only operator access → EBS SQLite + S3 artifacts → CloudWatch and budget alerts → validated rollback. Future target: ECR → ECS tasks in private subnets → ALB/WAF → RDS PostgreSQL, with IAM task role, S3, Secrets Manager, CloudWatch, and optional Bedrock Runtime. The two architecture flows are alternatives at different maturity stages.",
        "Step-by-step source-code walkthrough": "Read `infra/aws/README.md`, then `versions.tf`, `variables.tf`, `network.tf`, `security_groups.tf`, `compute.tf`, `iam.tf`, `ecr.tf`, `storage.tf`, `observability.tf`, and `budgets.tf`. Confirm the subnet has an internet-gateway route and maps a public IP, while the security group defines no inbound application rule; public IP here supplies outbound access and is not proof of a public listener. Check the EC2 instance profile permissions and exact SSM parameter ARNs. Verify ECR tag immutability/scanning, encrypted EBS, S3 block-public-access/versioning/encryption, CloudWatch alarm, and budget. Then compare `docs/21_AWS_DEPLOYMENT_RUNBOOK.md` and `docs/08_AWS_DEPLOYMENT.md`; they describe a future ECS/RDS target, not these EC2 resources. The infrastructure remains preparation only with no account apply evidence.",
        "Practical exercise (optional)": "Optional read-only study: draw a two-column map of current Terraform and future ECS target. For each service write its owner, data/control it protects, IAM principal, network direction, failure signal, cost driver, and rollback method. You may inspect Terraform and documentation only. Do not run `apply`, change an AWS account, create backend state, or expose a port.",
        "Common mistakes": "Confusing public subnet with an open app port; conflating EC2 with ECS; assuming the runbook target matches current Terraform; using mutable image tags; checking only container health; storing secrets in Terraform state or user data; treating a Terraform plan as approval; assuming a budget alert enforces a hard spend limit; or scaling SQLite-backed instances horizontally.",
        "Security and architecture trade-offs": "Separate CI deployment identity, EC2/task runtime identity, and human operator identity. Scope IAM resources and actions; keep SSM parameters as references and do not put values in Terraform variables/state. Restrict ingress, egress, metadata service, artifact access, ECR, and logs. Use encrypted versioned backups and test restore. Review provider versions and lock files. Terraform state is sensitive infrastructure data. A public egress subnet has a different exposure and cost profile from private subnets with VPC endpoints or NAT. A future Bedrock integration would require a separately reviewed task role scoped to model/inference-profile ARNs and Guardrail IDs; current IAM contains no Bedrock action.",
        "Interview questions and answers": "1. What does Terraform `plan` prove? Answer: it shows a proposed state transition against the selected state/config; it does not authorize or prove deployment. 2. What is the point of Terraform state? Answer: map configuration resources to remote identities and track managed attributes; secure and lock it. 3. Why image digest over `latest`? Answer: reproducible promotion and rollback. 4. Is the checked-in network private? Answer: no; it has an internet-gateway route and public IP mapping for outbound bootstrap, though no inbound application rule is defined. 5. Why not run ECS replicas with current SQLite? Answer: local SQLite state and artifacts are not a shared multi-instance persistence design. 6. Is AWS deployed? Answer: no; the Terraform is preparation and the runbook’s ECS/RDS design is future reference.",
        "Summary and revision notes": "The code prepares a constrained single EC2 deployment; the runbook describes a distinct future ECS/RDS target. Learn the Terraform lifecycle and state risks, trace each actual resource and IAM scope, use immutable images, verify health and rollback, and keep cloud changes behind review. No AWS deployment is claimed."
    },
}


_TECHNICAL_REFERENCES = {
    "module-07-registry-drift": "**Official references:** [MLflow Tracking](https://mlflow.org/docs/latest/tracking/) · [MLflow Model Registry](https://mlflow.org/docs/latest/ml/model-registry/)",
    "module-10-llm-fundamentals": "**Official references:** [Bedrock Converse API](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html) · [Bedrock inference parameters](https://docs.aws.amazon.com/bedrock/latest/userguide/model-parameters.html) · [Bedrock model access](https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html)",
    "module-11-byok-provider": "**Official references:** [Bedrock Converse API](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html) · [Use Guardrails with Converse](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-use-converse-api.html) · [Enforce a Guardrail in IAM](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-permissions-id.html)",
    "module-12-rag-evaluation": "**Official references:** [Bedrock Knowledge Base retrieval](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-how-retrieval.html) · [Bedrock model evaluation](https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation.html)",
    "module-09-docker-cloud": "**Official references:** [Terraform init](https://developer.hashicorp.com/terraform/cli/commands/init) · [Terraform plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [Terraform apply](https://developer.hashicorp.com/terraform/cli/commands/apply) · [AWS provider Bedrock Guardrail resource](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/bedrock_guardrail)",
}


_BEDROCK_DEPLOYMENT_APPENDIX = r"""A production deployment can keep model settings in reviewed, non-secret configuration (`AWS_REGION`, approved `BEDROCK_MODEL_ID`, `BEDROCK_GUARDRAIL_ID`, immutable guardrail version, max output tokens, temperature/top-p, timeout, retry cap, and per-request budget). Do not treat a model ID as a secret. The running task gets temporary credentials from its ECS task role; it must not receive a developer access key. The IAM policy should allow `bedrock:InvokeModel` only for the selected foundation-model or inference-profile ARN, and can use the `bedrock:GuardrailIdentifier` condition to require a specific guardrail/version. Cross-region inference profiles require reviewing the full set of destination regions and their data-routing implications.

An IaC pattern for the guardrail itself is shown below; this is a teaching example and is not part of this repository's current Terraform. A guardrail policy should be tuned against false positives/negatives, then versioned. IAM and application code must pass the same published version. Guardrails do not inspect every tool field, so tool-result validation and authorization stay in the application.

```hcl
resource "aws_bedrock_guardrail" "assistant" {
  name                      = "bank-assistant"
  blocked_input_messaging   = "I cannot process that request."
  blocked_outputs_messaging = "I cannot provide that response."

  content_policy_config {
    filters_config {
      type            = "PROMPT_ATTACK"
      input_strength  = "HIGH"
      output_strength = "NONE"
    }
  }

  sensitive_information_policy_config {
    pii_entities_config {
      type           = "EMAIL"
      action         = "ANONYMIZE"
      input_enabled  = true
      output_enabled = true
    }
  }
}

resource "aws_bedrock_guardrail_version" "release" {
  guardrail_arn = aws_bedrock_guardrail.assistant.guardrail_arn
  description   = "Reviewed release candidate"
  skip_destroy  = true
}
```

The live path is: verify account/Region model access and quotas → define data and threat policy → create a draft guardrail and adversarial test set → review and publish a numbered guardrail version → scope task-role IAM and verify denied requests without the required guardrail → deploy the adapter behind an internal feature flag → run integration, grounding, privacy, injection, latency, quota, and cost tests → pilot with synthetic or approved low-risk traffic → watch CloudWatch/service/application metrics → widen only after named-owner approval → restore the prior model/prompt/guardrail tuple or disable inference on regression. Model availability, supported parameters, SDK/API shape, regional routing, pricing, and provider quota must be checked again for the chosen model and deployment Region. AWS_BANK has not performed these steps or provisioned these resources."""


_TECHNICAL_WALKTHROUGHS = {
    "module-00-ai-architect-foundations": (
        "An architecture is a decomposition of responsibility and trust: caller, identity, policy, domain operation, state, and evidence have different jobs. A module boundary needs a contract, owner, permission set, resource budget, quality gate, and failure response. Select rules, classifiers, retrieval, or an LLM from the task and error consequence; do not start by selecting a model.",
        "The protected `admin` dependency is an example of a policy boundary: session identity is resolved before privileged work. In an AI system, authorization is computed by trusted application code, not inferred from model text. This route teaches access control; it does not implement model selection or verify answer truth.",
    ),
    "module-02-system-architecture": (
        "A web AI service has a control path (identity, policy, validation, configuration, budgets) and a data path (request, domain logic, model/retrieval adapter, persistence, response). Keep provider-specific logic behind an adapter while identity, financial actions, and audit remain application responsibilities.",
        "AWS_BANK is a single-process FastAPI modular monolith: `main.py` owns startup/auth/model lifecycle, `domains.py` owns AI/RAG routes, and `banking.py` owns ledger routes. SQLite and local artifacts are actual local stores. ECS/RDS are future design options, not deployed components. A healthy process does not prove model quality, authorization coverage, or recoverability.",
    ),
    "module-05-model-evaluation": (
        "Training fits parameters on training data; validation chooses the model and operating threshold; a final test estimates performance after choices are frozen. For binary classification, a score becomes a decision only after `score >= threshold`. Precision = TP/(TP+FP), recall = TP/(TP+FN); PR-AUC summarizes their trade-off across thresholds. Choose the threshold from error costs and review capacity, not convention. Fit preprocessing only on training rows and use time-based splits when future leakage is possible.",
        "In `train`, the app creates a stratified synthetic split, fits `StandardScaler` plus balanced `LogisticRegression`, predicts probabilities, applies an illustrative 0.5 threshold, computes precision/recall/F1/PR-AUC, then stores a candidate artifact. `fit` learns coefficients; `predict_proba` returns scores; the comparison creates labels; metrics compare them to synthetic held-out truth; persistence creates a candidate, not an approved model. Synthetic labels and one split cannot establish real fraud performance, fairness, calibration, or an approved bank threshold.",
    ),
    "module-07-registry-drift": (
        "MLOps connects repeatable training to controlled serving. MLflow Tracking records a run’s parameters (choices), metrics (measurements), code/data identity, and artifacts (files). The Model Registry adds named versions and lifecycle metadata/aliases. A run is evidence; approval decides whether a version can serve. Input drift is distinct from concept drift or measured outcome degradation; PSI is a distribution-change signal, not proof of model failure.",
        "`mlflow_log` is optional and writes local tracking only when enabled. The SQLite `models` table is the pointer used by this app’s promotion/scoring flow; it is not the MLflow Model Registry. Promotion checks artifact integrity, candidate state, fresh evaluation, and current thresholds before updating the active pointer and audit record. PSI records investigation evidence; it does not auto-retrain or promote.",
    ),
    "module-09-docker-cloud": (
        "Terraform describes desired infrastructure in HCL. `init` prepares providers/backend; `plan` compares configuration and state and previews changes; reviewed `apply` performs those changes and updates state. State maps resource addresses to real identities, so protect it with encryption, locking, backups, and least-privilege access. Variables parameterize non-secret differences; secrets should be fetched by workload identity rather than copied into state or user data.",
        "The extracted HCL is the actual network preparation: the VPC enables DNS; the subnet maps public IPs and the route table uses an Internet Gateway for outbound bootstrap, while no inbound app rule is defined. Current Terraform prepares one EC2-oriented deployment with SSM, ECR, EBS, S3, IAM, CloudWatch, and a budget; no Bedrock invocation or ECS/RDS stack is present. The separate ECS/Fargate + private subnet + ALB/WAF + RDS design is future reference, and Terraform has not been applied.",
    ),
    "module-10-llm-fundamentals": (
        "An autoregressive model selects each next token conditioned on prior tokens and prompt/context. A hallucination is a plausible claim that lacks factual support. Temperature and top-p change sampling; `maxTokens` caps output; none proves truth. A system prompt is guidance, not authorization or verification. Safer systems constrain the task, retrieve permission-checked evidence, require citations, abstain on weak evidence, validate output, and evaluate errors against representative cases.",
        "The app’s `offline_answer` returns fixed curated strings for a few keyword branches and a fixed ‘No verified answer’ fallback; it does not call an LLM. This avoids generative hallucinations in the default path, but substring matches can still produce shallow or irrelevant answers. RAG is separate and does not call a model. The `grounded` flag is a prefix heuristic, not factual verification. Optional OpenAI-compatible code uses temperature zero but has no citation verifier or groundedness check. Bedrock is not implemented.",
    ),
    "module-11-byok-provider": (
        "An inference gateway separates stable application policy from provider-specific request/response formats. Before dispatch it can enforce actor, schema, provider/model allowlist, rate limit, input/output budget, timeout, and safe error mapping. After dispatch it validates output and records minimized telemetry. Whitespace counts are rough estimates; production token/cost accounting should use provider-reported usage and a provider tokenizer.",
        "`/api/llm/query` resolves identity/Tutor role, loads settings, and calls `SHARED_GATEWAY`. Current adapters are deterministic offline and optional OpenAI-compatible; there is no Bedrock adapter. The gateway checks actor/question/config/rate/timeout but estimates tokens by splitting on whitespace. The OpenAI adapter’s temperature zero is not a hallucination control. This route has no ACL-aware retrieval chain, prompt-injection filter, citation verifier, or factuality detector. It prevents live-model errors by defaulting offline; it does not demonstrate production hallucination mitigation for external inference.",
    ),
    "module-12-rag-evaluation": (
        "RAG has two distinct stages: retrieval finds candidate evidence; generation turns it into an answer. Lexical retrieval ranks shared terms; here the score is `(query-term overlap + 2 × title overlap) / query-term count`. `top_k` caps results and a positive-score filter rejects only zero overlap. Recall@k checks whether a relevant document appears in the first k; MRR rewards its rank. Neither measures claim-level answer support. Evaluate retrieval and answer grounding separately.",
        "`retrieve_lessons` ranks local lesson rows and returns excerpts/citation metadata. `rag_query` abstains when there are no hits; if any hit has positive overlap, it returns a fixed sentence plus excerpts. No LLM generates this answer, so it avoids generation hallucinations but can still surface false relevance: a weak nonzero match counts as evidence, with no semantic confidence threshold or claim-to-citation check. The corpus is local lesson content, not external banking policy, and RAG is separate from `/api/llm/query`.",
    ),
    "module-13-agents-hitl": (
        "An agent combines model reasoning with tools and state. Treat model output as a proposal: a policy engine validates intent, tool adapters constrain scope/arguments, durable state handles retries/idempotency, and a distinct human approves high-impact actions. Failure, replay, and timeout handling belong to the state machine, not the prompt.",
        "AWS_BANK implements a deterministic maker-checker case route and synthetic agent-state evaluation, not LangGraph or an autonomous agent. The review handler checks role, case state, decision, and requester/reviewer separation before database update and audit. The fixed evaluation’s zero unauthorized calls is simulation evidence, not a live-agent red-team result.",
    ),
    "module-14-ai-governance": (
        "A credible evaluation stack combines unit/contract tests, versioned golden sets, retrieval metrics, adversarial security cases, human review for ambiguous quality, and production outcome monitoring. Set release thresholds before testing. Interpret pass rate with dataset coverage, sampling method, false-negative risk, and blind spots.",
        "The app combines a few keyword checks, synthetic held-out ML metrics, three tiny RAG ranking cases, fixed agent states, and a few hard-coded security strings. These are smoke checks, not LLM-as-judge, broad red-team testing, factuality certification, or production model validation. `security_eval` calls the offline answer function, so it cannot prove how a real model handles prompt injection. Use a pass to identify covered cases, not to claim the risk is solved.",
    ),
    "module-06-credit-aml": (
        "Rules encode explicit predicates; supervised models estimate patterns from labeled examples. A rule output depends on threshold and coverage and is not a calibrated probability. A governed case flow separates signal detection from authorized disposition and records rule version, requester, reviewer, decision, and timestamp.",
        "The AML path applies synthetic amount/velocity/geography/tenure conditions, records a rule version, and creates a pending case when signals exist. The review route requires an admin and blocks requester self-review. This is not sanctions screening, a learned model, or an autonomous account action; thresholds have no production calibration.",
    ),
    "module-08-governance-audit": (
        "Authentication establishes a principal; authorization decides whether that principal may act on a resource; audit records a governed event; telemetry measures system health. These controls live at trusted service boundaries. A prompt or frontend display cannot authorize access. Production audit should be tamper-evident and exclude secrets and unnecessary personal content.",
        "The local app resolves signed sessions, checks route roles, and writes application-managed audit metadata. SQLite audit rows are not immutable compliance evidence and do not replace SSO/MFA, retention, alerting, or separation of duties. For RAG, authorize before context assembly; logging prompt bodies can create a sensitive data store.",
    ),
    "module-15-capstone": (
        "A release decision joins source revision, build artifact, tests, model/data lineage, security review, deployment state, operational signals, and rollback ownership. A passing suite does not prove cloud deployment; a healthy process does not prove task quality; a diagram does not prove code behavior. Track acceptance dimensions separately and make unresolved high-impact risks visible.",
        "Assemble the source and test evidence while separating synthetic local results from deployment-dependent claims. Include failure scenario, authorization boundary, AI limitation, cost/latency controls, owner, and reversible next step. The lab itself must not create AWS resources or invoke paid inference.",
    ),
    "module-15-interview-prep": (
        "Structure technical answers as requirement → choice → data/control flow → evidence → trade-off → recovery. State assumptions and distinguish measured behavior from proposed architecture. For ML name dataset/split/metric/threshold; for LLM name grounding/abstention/authorization; for cloud name the exact resource and whether it exists.",
        "A correct Bedrock answer here is that the default gateway is offline and there is no Bedrock adapter or invocation permission. A correct MLOps answer distinguishes optional local MLflow Tracking from the SQLite serving registry. A correct AWS answer distinguishes prepared EC2 Terraform from the future ECS/RDS runbook. Name the test or deployment evidence still required to close each gap.",
    ),
}


_ADDITIONAL_FLOW_TARGETS = {
    "module-07-registry-drift": [("app/main.py", "mlflow_log")],
    "module-10-llm-fundamentals": [("app/genai.py", "InferenceGateway")],
    "module-11-byok-provider": [("app/genai.py", "InferenceGateway"), ("app/genai.py", "OpenAICompatibleAdapter")],
    "module-12-rag-evaluation": [("app/domains.py", "rag_query")],
    "module-14-ai-governance": [("app/domains.py", "security_eval")],
}


def _supplemental_source(relative, symbol):
    """Return an exact, bounded Python source excerpt for a follow-on path."""
    path = Path(__file__).resolve().parent.parent / relative
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        node = next(n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == symbol)
        source_lines = path.read_text(encoding="utf-8").splitlines()
        end_line = node.end_lineno or node.lineno
        excerpt = "\n".join(source_lines[node.lineno - 1:end_line])
        lines = excerpt.splitlines()
        if len(lines) > 42:
            excerpt = "\n".join(lines[:42]) + "\n# … excerpt continues in the referenced source file"
        return excerpt, f"Verified symbol: `{symbol}` in `{relative}` (source lines {node.lineno}–{end_line})."
    except (OSError, SyntaxError, StopIteration):
        return "", f"Source extraction unavailable; inspect `{relative}` directly."


def _catalog_entry(slug, title, category, difficulty, minutes, prerequisites, source_files, endpoint, snippet, lab, decision, cloud, security, failure, next_module, diagram):
    """Build a continuous, source-grounded lesson with an optional practice section."""
    source_text = ", ".join(source_files)
    code, source_note = _source_flow(slug, snippet)
    sections = {
        "Learning objectives": f"After this lesson, you should be able to explain {title} in plain language; trace its real request and data path in AWS_BANK; identify the validation, authorization, and persistence boundaries; diagnose the documented failure; and distinguish implemented behavior from cloud design proposals. You can read the lesson without running any exercise.",
        "Beginner explanation": f"Think of {title} as a defined station in a bank operation: it receives a request, checks whether the request is allowed and well formed, performs one bounded task, and returns evidence of what happened. This separation matters because a correct answer is not enough if the caller was unauthorized, the input was unsafe, or the result cannot be explained. In this application, the concrete setting is {category}; the lesson below follows the implementation rather than assuming a generic cloud service.",
        "Technical explanation": f"Start at {endpoint or 'the source-guided workflow'}. The browser or API caller supplies a bounded request. FastAPI resolves the signed-in principal and route dependencies before domain logic runs. The handler validates or normalizes inputs, calls the relevant function below, and returns a structured response; paths that change state persist through the application’s existing store and audit helpers. A failure should stop at the failing boundary, preserve authorization, and return a safe status rather than silently continuing. Prerequisite knowledge: {prerequisites}",
        "Enterprise design and trade-offs": f"The current decision is: {decision} The value is an inspectable, bounded flow whose behavior can be traced and tested. The cost is that a local monolith and its current persistence/runtime are not automatically multi-region, horizontally scalable, or production-certified. For a future enterprise deployment, evaluate ownership, availability, recovery time, data retention, operational burden, and measured workload before choosing managed replacements. {cloud}",
        "Architecture flow": f"Follow the diagram from left to right: identify the initiating component, the policy or validation checkpoint, the operation, and the returned or persisted evidence. For this module the relevant route is {endpoint or 'a source-only comparison'}. Current boundary: {security} The diagram is an explanation of the repository’s stated flow, not evidence that a cloud service has been provisioned.",
        "Step-by-step source-code walkthrough": f"Source files: {source_text}. {source_note}\n\n```python\n{code}\n```\n\nHow to read it: first locate the function signature and note what arrives from the caller. Next follow each guard in execution order: a rejected request must stop before privileged work or writes. Then identify the operation and its return value. Finally trace the caller, any store or adapter it invokes, and the response or audit evidence. This module’s diagnostic case is: {failure} The relevant API or operation is {endpoint or 'not exposed as a live API'}.",
        "Practical exercise (optional)": f"You may skip this and continue studying; completing it is not required to mark the lesson read. If you choose to practice, use synthetic, isolated inputs only. Objective: {lab} Expected evidence: observe the bounded result, explain which check produced it, and name what the result does not prove. No cloud mutation, customer data, or external inference is needed.",
        "Common mistakes": f"Avoid these errors when explaining {title}: treating a successful container health check as proof of application authorization; assuming a proposed AWS service is already connected; skipping validation because the UI looks trusted; confusing a test simulation with production evidence; and changing a failure path by weakening its guard. For this implementation specifically, remember: {failure}",
        "Security and architecture trade-offs": f"The control boundary is {security} Backend checks remain authoritative even when the UI hides an action. Keep inputs bounded, do not place credentials or sensitive records in prompts/logs, and preserve the existing audit and reviewer boundaries. The architectural trade-off is {decision} A future mapping may consider {cloud}, but doing so requires separate deployment, identity, network, resilience, and cost evidence.",
        "Interview questions and answers": f"1. What problem does {title} solve? Answer: it provides a bounded, explainable step in the {category} workflow.\n2. Where is it implemented? Answer: {source_text}; the walkthrough shows the matching source symbol when one exists.\n3. What happens on the failure path? Answer: {failure}; diagnose at the cited guard or operation and preserve its safety boundary.\n4. What is the main trade-off? Answer: {decision}; explain the operational consequence rather than calling the choice universally best.\n5. What is not proven by this lesson? Answer: {cloud} Source and local tests establish only the behavior they actually cover.",
        "Summary and revision notes": f"Remember the sequence: caller → identity and validation → bounded operation → persistence/adapter when applicable → response and evidence. The key design decision is: {decision} The critical security boundary is: {security} Revisit {source_text} and explain the failure case in your own words. Continue next to {next_module}. The practical exercise is optional; reading and understanding the explanation is sufficient to study the material."
    }
    default_walkthrough = sections["Step-by-step source-code walkthrough"]
    sections.update(_TECHNICAL_LESSONS.get(slug, {}))
    if slug in _TECHNICAL_WALKTHROUGHS:
        concept, application = _TECHNICAL_WALKTHROUGHS[slug]
        custom_walkthrough = sections["Step-by-step source-code walkthrough"]
        if slug == "module-10-llm-fundamentals" and custom_walkthrough != default_walkthrough:
            sections["Enterprise design and trade-offs"] += "\n\n#### Future Bedrock request shape (reference only; not implemented here)\n\n" + custom_walkthrough
        language = "hcl" if slug == "module-09-docker-cloud" else "python"
        has_verified_source = "Verified symbol:" in source_note or "Verified Terraform resources" in source_note
        excerpt_title = "Actual application source" if has_verified_source else "Illustrative or test excerpt (not a runtime implementation)"
        excerpt = f"### {excerpt_title}\n\n{source_note}\n\n```{language}\n{code}\n```"
        follow_on = []
        for relative, symbol in _ADDITIONAL_FLOW_TARGETS.get(slug, []):
            extra_code, extra_note = _supplemental_source(relative, symbol)
            if extra_code:
                follow_on.append(f"**Follow-on source: `{relative}` · `{symbol}`**\n\n{extra_note}\n\n```python\n{extra_code}\n```")
        follow_on_text = "\n\n### Continue the call flow into the next component\n\n" + "\n\n".join(follow_on) if follow_on else ""
        sections["Step-by-step source-code walkthrough"] = (
            f"**Source files:** {source_text}.\n\n"
            f"### Technical concept to learn first\n\n{concept}\n\n"
            f"{excerpt}\n\n"
            f"### What this code means in AWS_BANK\n\n{application}\n\n"
            f"### Failure case to trace\n\n{failure}"
            f"{follow_on_text}"
        )
    elif not sections["Step-by-step source-code walkthrough"].startswith("Source files:"):
        sections["Step-by-step source-code walkthrough"] = f"Source files: {source_text}.\n\n" + sections["Step-by-step source-code walkthrough"]
    if slug in _TECHNICAL_REFERENCES:
        sections["Summary and revision notes"] += "\n\n" + _TECHNICAL_REFERENCES[slug]
    if slug == "module-11-byok-provider":
        sections["Enterprise design and trade-offs"] += "\n\n" + _BEDROCK_DEPLOYMENT_APPENDIX
    return {
        "slug": slug,
        "title": title,
        "category": category,
        "difficulty": difficulty,
        "duration_minutes": minutes,
        "source_files": source_files,
        "source_excerpt": snippet,
        "archify_diagram": _ARCHIFY_DIAGRAMS.get(slug),
        "sections": sections,
        "diagram": diagram,
        "lab": {
            "label": "Educational input",
            "minimum": 0,
            "maximum": 10,
            "default": 5,
            "instruction": lab,
            "validation": "The result must remain synthetic, bounded, and must not trigger a privileged or external action."
        },
        "assessment": {
            "question": f"Which evidence is authoritative when explaining {title} in AWS_BANK?",
            "options": [
                "Verified source references plus an executed bounded test",
                "A conceptual cloud diagram by itself",
                "An unverified screenshot or assumed provider behavior"
            ],
            "correct_index": 0,
            "explanation": "Source references establish what is implemented and a bounded test establishes observed behavior. Diagrams and screenshots are supporting evidence, not substitutes for source and execution."
        }
    }


MODULE_CATALOG = [
    _catalog_entry("module-00-ai-architect-foundations", "AI architect foundations", "Foundations", "Beginner", 35, "Python, HTTP, authentication, and basic cloud vocabulary.", ["app/main.py", "app/domains.py", "app/index.html"], "POST /api/login", "if u['role'] not in ('admin','bank_admin','super_admin'):raise HTTPException(403,'Administrator role required')", "Trace login → role resolution → a safe read route using an isolated TestClient.", "Keep the current inspectable monolith while making boundaries explicit.", "Use managed identity and private ingress only as a future reference boundary.", "Learning Academy and Tutor are admin-only; no secrets or arbitrary files are exposed.", "A normal user receives 403 from a privileged lesson or Tutor route.", "AWS_BANK system architecture", "User-->UI-->FastAPI-->RBAC-->SQLite"),
    _catalog_entry("module-02-system-architecture", "AWS_BANK system architecture", "Architecture", "Beginner", 40, "Module 1, HTTP, FastAPI, SQLite, and container vocabulary.", ["app/main.py", "app/banking.py", "Dockerfile", "compose.yaml"], "GET /api/health and GET /api/ready", "def home():return (Path(__file__).parent/'index.html').read_text()", "Trace the browser page and health/readiness boundaries without starting Docker.", "Keep source, runtime, persistence, and deployment concerns visible in one auditable flow.", "Map the local service to ECS/EC2, RDS, S3, IAM, and CloudWatch as proposed alternatives.", "Separate local synthetic data from future managed storage and identity.", "A healthy container does not prove authenticated application acceptance.", "Python, FastAPI, and API contracts", "Browser-->FastAPI-->SQLite-->Response"),
    _catalog_entry("module-05-model-evaluation", "Machine learning foundations", "Machine learning", "Intermediate", 45, "Statistics, arrays, classification, precision, recall, and F1.", ["app/main.py"], "POST /api/score", "amount=rng.lognormal(3.5+shift,1.2,n).clip(0,100000)", "Compare synthetic threshold and metric behavior in isolated tests.", "Use a small explainable baseline before introducing more complex models.", "A future platform may use SageMaker AI with governed artifacts and independent validation.", "Synthetic metrics are not lending or fraud certification; admin promotion is gated.", "A metric gate fails or the active artifact is missing; inspect the version and evidence first.", "MLOps lifecycle", "Features-->Model-->Metrics-->Decision"),
    _catalog_entry("module-07-registry-drift", "MLOps lifecycle", "MLOps", "Intermediate", 50, "Modules 3–5, model artifacts, evaluation, and operational monitoring.", ["app/main.py"], "POST /api/admin/models/{version}/promote", "def promote(version:int,u=Depends(admin)):", "Inspect candidate, active, archived, rollback, and PSI evidence with synthetic fixtures.", "Require evidence and human approval before promotion; do not auto-promote on drift.", "SageMaker Model Registry or an equivalent managed registry is a future mapping, not current deployment.", "Admin-only promotion, rollback, drift checks, and audit metadata protect the lifecycle.", "Drift is detected without labeled performance evidence; investigate rather than retrain automatically.", "LLM fundamentals and parameters", "Train-->Evaluate-->Promote-->Monitor-->Rollback"),
    _catalog_entry("module-10-llm-fundamentals", "LLM fundamentals and parameters", "GenAI", "Intermediate", 45, "Python, HTTP, prompts, tokens, and basic model-risk concepts.", ["app/genai.py", "app/domains.py"], "POST /api/llm/query", "class InferenceGateway:", "Use mocked gateway tests to compare policy-disabled, timeout, and bounded-success paths.", "Keep provider-neutral policy and explicit external-inference enablement.", "Bedrock or another provider can be an approved adapter after security and cost review.", "Tutor is admin-only; output is untrusted; tokens and provider keys are never logged.", "A provider is disabled, missing a key, or exceeds a token budget; verify the safe error path.", "LLMOps and observability", "Question-->Policy-->Gateway-->Adapter-->Safe response"),
    _catalog_entry("module-11-byok-provider", "LLMOps and observability", "LLMOps", "Advanced", 50, "Module 10, observability, budgets, and secret-handling principles.", ["app/genai.py", "app/domains.py", "docs/14_LLMOPS.md"], "POST /api/llm/query and GET /api/admin/providers/status", "result=SHARED_GATEWAY.invoke(actor=u['username'],question=x.question,context=enriched_context,config=GatewayConfig.from_mapping(cfg),history=chat_history)", "Run mocked provider status and gateway telemetry checks without external inference.", "Environment-only BYOK is an interim mechanism; durable rotation requires an approved secret manager.", "Use IAM, Secrets Manager, CloudWatch, and a provider adapter only as proposed future controls.", "Provider configuration and BYOK status are admin-only and masked.", "A request fails after the policy gate; inspect request ID, safe metadata, and adapter error class.", "RAG architecture", "Request-->Budget-->Provider adapter-->Telemetry"),
    _catalog_entry("module-12-rag-evaluation", "RAG architecture", "RAG", "Advanced", 45, "Retrieval, lexical search, citations, abstention, and evaluation basics.", ["app/domains.py"], "POST /api/rag/query", "ranked.sort(key=lambda x:(x[0],x[1]),reverse=True)", "Query the curated lesson corpus and compare citation/abstention behavior.", "Use bounded local lexical retrieval before claiming vector search or embeddings.", "A future design may use managed embeddings, a vector store, and reranking with citation validation.", "RAG is admin-only in the current policy; retrieved content remains synthetic and source-bounded.", "No sufficient overlap produces an abstention; inspect the question and corpus rather than fabricating an answer.", "Agentic AI and LangGraph", "Question-->Retrieve-->Cite or abstain-->Answer"),
    _catalog_entry("module-13-agents-hitl", "Agentic AI and LangGraph", "Agents", "Advanced", 50, "State machines, routing, retries, tools, and human approval.", ["app/domains.py", "docs/15_AGENTIC.md"], "POST /api/cases/{id}/review", "if r['requester']==u['username']:raise HTTPException(403,'Maker-checker: requester cannot approve their own case')", "Compare the implemented maker-checker workflow with a conceptual StateGraph lab; no LangGraph runtime is claimed.", "Use explicit state and human approval for sensitive actions rather than autonomous side effects.", "Managed workflow/orchestration services are future options; no external tool is enabled here.", "Allowlisted capabilities, admin policy, maker-checker separation, and no automatic financial action.", "A requester attempts self-review; the backend rejects the decision and preserves the case boundary.", "Human-in-the-loop governance", "State-->Policy-->Auto path or Human review-->Audit"),
    _catalog_entry("module-06-credit-aml", "Human-in-the-loop governance", "Governance", "Intermediate", 40, "RBAC, case lifecycle, synthetic banking workflows, and audit metadata.", ["app/domains.py", "app/main.py", "app/banking.py"], "POST /api/cases/{id}/review", "c.execute('UPDATE cases SET status=?,reviewer=?,reviewed=? WHERE id=?',(x.decision,u['username'],stamp(),case_id))", "Create an isolated synthetic case and verify requester/reviewer separation.", "Keep approval as an explicit, auditable boundary owned by an authorized human.", "Future enterprise workflows need durable queues, identity federation, and immutable audit.", "No money movement or customer data is used; review authorization is backend-enforced.", "A review is rejected; inspect role, requester identity, and case status.", "AI evaluation", "Alert-->Case-->Reviewer-->Decision-->Audit"),
    _catalog_entry("module-14-ai-governance", "AI evaluation", "Evaluation", "Advanced", 45, "ML metrics, deterministic tests, RAG limits, and security evaluation concepts.", ["app/domains.py"], "POST /api/admin/evals/run", "for q,expected in EVAL_SET:", "Run the supported offline evaluation suite and identify what it does not prove.", "Label deterministic keyword coverage and synthetic metrics honestly instead of calling them safety certification.", "Managed evaluation pipelines are future reference architecture only.", "Evaluation execution and history are admin-only; reports contain bounded evidence rather than secrets.", "A pass rate is high but external judge, factuality, and provider evidence are absent; record the limitation.", "AWS cloud architecture", "Dataset-->Evaluation suite-->Evidence-->Governance decision"),
    _catalog_entry("module-09-docker-cloud", "AWS cloud architecture", "Cloud", "Advanced", 50, "Containers, IAM, VPC, ECR, SSM, storage, and operational evidence.", ["Dockerfile", "compose.yaml", "docs/21_AWS_DEPLOYMENT_RUNBOOK.md", "scripts/aws/Invoke-AWSBankSSM.ps1"], "No live cloud endpoint; source-guided runbook", "container_name: aws-bank-app", "Read the deployment/runbook evidence and separate source readiness from an actual AWS operation.", "Use immutable artifacts, bounded deployment helpers, health checks, and rollback evidence.", "EC2/ECS, ECR, SSM, RDS, S3, Secrets Manager, IAM, and CloudWatch are proposed mappings unless logs prove deployment.", "No cloud mutation is allowed by the lab; credentials and deployment commands stay out of content.", "A digest or health check matches but served HTML is stale; inspect the actual response and image contents.", "Azure architecture comparison", "Source-->Image-->Registry-->Runtime-->Health and rollback evidence"),
    _catalog_entry("module-12-azure-comparison", "Azure architecture comparison", "Cloud", "Advanced", 35, "AWS services, identity, containers, storage, and cost vocabulary.", ["docs/22_AZURE_DEPLOYMENT_RUNBOOK.md"], "No live cloud endpoint; comparison only", "ACR immutable image → Azure Container Apps in an internal environment", "Build a source-only AWS-to-Azure responsibility map; do not provision resources.", "Compare ownership and control boundaries, not product names alone.", "Azure Container Apps, ACR, managed database, Key Vault, Entra ID, and Monitor are proposed analogues.", "Provider comparison must not imply deployed resources or available credentials.", "A mapping hides a semantic difference; inspect identity, storage durability, networking, and rollback assumptions.", "Enterprise AI governance", "Workload-->Identity-->Runtime-->Storage-->Observability"),
    _catalog_entry("module-08-governance-audit", "Enterprise AI governance", "Security", "Advanced", 50, "Authentication, RBAC, audit trails, model risk, and release gates.", ["app/main.py", "app/domains.py", "docs/18_RELEASE_GATES.md"], "GET /api/admin/governance/summary", "with db() as c:c.execute('INSERT INTO audit(ts,actor,action,detail) VALUES(?,?,?,?)',(now(),actor,action,json.dumps(detail)))", "Review a synthetic audit event and classify implemented versus missing production controls.", "Keep audit metadata bounded and correlate decisions with actor, action, and evidence.", "Immutable audit, SSO/MFA, encryption, and centralized monitoring are release requirements, not current claims.", "Admin-only governance views; no hashes, secrets, prompts, or private configuration are rendered.", "An authorization test fails; reproduce with an isolated user and preserve the 403 evidence.", "Capstone investigation workflow", "Actor-->RBAC-->Operation-->Audit-->Review"),
    _catalog_entry("module-15-capstone", "Capstone investigation workflow", "Capstone", "Advanced", 60, "All previous modules and the ability to read tests and acceptance evidence.", ["app/main.py", "app/domains.py", "app/index.html"], "Multiple bounded routes; no single capstone endpoint", "c.execute('INSERT INTO learning_progress(username,slug,completed,last_visited,exercise_status,updated) VALUES(?,?,?,?,?,?) ON CONFLICT(username,slug) DO UPDATE SET completed=excluded.completed,last_visited=excluded.last_visited,exercise_status=excluded.exercise_status,updated=excluded.updated'", "Assemble a source-only evidence package with architecture, security, test counts, limitation, and next action.", "Separate source acceptance, browser validation, local deployment, AWS deployment, and real-provider verification.", "A future enterprise capstone may use managed identity, durable data, observability, and controlled rollout.", "Synthetic data, admin-only Academy, no live migration, no credential reset, and no paid inference.", "Evidence statuses disagree; reconcile checkpoint, logs, source, and executed command output before deciding.", "AI Architect interview preparation", "Question-->Evidence-->Risk decision-->Approval gate"),
    _catalog_entry("module-15-interview-prep", "AI Architect interview preparation", "Interview", "Advanced", 35, "All modules and the ability to explain trade-offs without overstating implementation.", ["tests/test_rbac_ai_governance.py", "app/main.py", "app/domains.py"], "No dedicated endpoint; guided source review", "assert user.get(path).status_code == 403", "Answer one architecture, one security, one operations, and one failure-recovery scenario using exact source references.", "Use evidence language: implemented, simulated, conceptual, deployment-dependent, or not verified.", "Translate the local system to enterprise services only as an explicit future design.", "Do not claim LangGraph, vector RAG, real provider, or AWS acceptance unless executed evidence exists.", "An interview answer overclaims a feature; return to the source path and classify the evidence boundary.", "Course completion and next review", "Question-->Source-->Trade-off-->Evidence boundary-->Decision"),
]
