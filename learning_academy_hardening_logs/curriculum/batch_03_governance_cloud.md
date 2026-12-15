# Batch 3 — governance and cloud boundaries

## Module 8 — audit, governance, and secure operations

### Objectives and prerequisites
Correlate actor/action/detail records, distinguish implemented controls from release requirements, and design an operational review. Prerequisites: auth and model lifecycle.

### Technical explanation and walkthrough
`app/main.py:30` `audit()` writes actor/action/detail metadata; domain operations use `record()` in `app/domains.py`. `docs/18_RELEASE_GATES.md` documents missing production controls such as CSRF, MFA, immutable logs, encryption, and independent validation. Logs intentionally avoid passwords and provider keys.

### Diagram and flow
```mermaid
flowchart LR
  Action[Authenticated action] --> Policy[RBAC/policy check]
  Policy --> Operation[Bounded operation]
  Operation --> Audit[(Audit metadata)]
  Audit --> Review[Evidence review/incident response]
```

### Lab — GUIDED
Select a synthetic train, login, or progress event and identify actor, action, timestamp, and safe detail fields. Expected result: no secret values are required to reconstruct who did what.

### Troubleshooting, security, trade-offs
SQLite audit is local and mutable by the application; it is not immutable compliance evidence. Production requires append-only controls, access reviews, retention, alerting, and separation of duties.

### Interview answers
**What is audit versus observability?** Audit proves governed actions; observability explains system health. **Why not log prompts?** Full prompts/responses may contain sensitive data; record bounded metadata by default.

## Module 9 — Docker and cloud architecture

### Objectives and prerequisites
Explain local container protections and map them to AWS/Azure reference components. Prerequisites: Module 2.

### Technical explanation and walkthrough
`Dockerfile` builds the FastAPI image; `compose.yaml` uses a non-root/read-only constrained process, localhost binding, tmpfs, dropped capabilities, memory/CPU/PID limits, and healthcheck. `docs/21_AWS_DEPLOYMENT_RUNBOOK.md` and `docs/22_AZURE_DEPLOYMENT_RUNBOOK.md` are runbook references, not evidence of deployment.

### Diagram and data flow
```mermaid
flowchart LR
  Dev[Source + tests] --> Image[Immutable image]
  Image --> Local[Compose localhost]
  Image -. reference .-> ECS[ECS/Fargate]
  ECS --> RDS[RDS PostgreSQL]
  ECS --> S3[S3 artifacts]
  ECS --> SM[Secrets Manager]
  ECS -. alternative .-> Azure[Container Apps + Key Vault]
```

### Lab — CONCEPTUAL
Review the Compose security settings and write the AWS replacement for each local dependency. No Docker command or deployment is run. Expected result: clear separation between source evidence and deployment readiness.

### Troubleshooting, security, trade-offs
Read-only root filesystems require explicit writable mounts/tmpfs. SQLite and local artifacts fail horizontal scaling. Cloud adds cost and operational complexity but enables HA, managed backups, IAM, and network policy.

### Interview answers
**Why immutable images?** Repeatable rollback and supply-chain evidence. **What is the first cloud security boundary?** Private networking, least-privilege IAM, TLS, secret manager, and controlled ingress—not merely moving the container.

## Module 10 — LLM fundamentals and inference parameters

### Objectives and prerequisites
Explain tokens, context, output limits, temperature, latency, budget, and untrusted output using the actual gateway. Prerequisites: Python/HTTP.

### Technical explanation and walkthrough
`app/genai.py:79` `OpenAICompatibleAdapter` builds a bounded chat request but is policy-disabled by default. `app/genai.py:160` `InferenceGateway.invoke()` enforces actor presence, rate limits, provider selection, timeout, output tokens, and total token budget. `app/domains.py:201` exposes the authenticated query route and audits safe metadata only.

### Diagram and flow
```mermaid
sequenceDiagram
  User->>API: question + bounded context
  API->>Gateway: auth/rate/token policy
  Gateway->>Adapter: normalized request
  Adapter-->>Gateway: text/error/timeout
  Gateway-->>User: bounded response + usage metadata
```

### Lab — SIMULATED
Use mocked transport tests to trigger success, missing key, policy-disabled, timeout, invalid response, and token-limit branches. Expected result: no network access and no key in output.

### Troubleshooting, security, trade-offs
Higher output limits increase cost/latency. Context must be explicitly authorized; model output is untrusted. The current provider adapter is integration-ready, not real-provider verified.

### Interview answers
**Why estimate tokens?** To enforce predictable cost and response limits. **Why temperature 0?** It reduces variability for a governed explanation path; it is not a factuality guarantee. **Why policy-disable by default?** Prevent accidental billable or data-leaking calls.
