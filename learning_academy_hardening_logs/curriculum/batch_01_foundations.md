# Batch 1 — application foundations

## Module 2 — AWS_BANK system architecture

### Objectives and prerequisites
Trace the browser, FastAPI, SQLite, artifact, and container boundaries; distinguish current local implementation from AWS reference architecture. Prerequisites: HTTP, Python modules, and basic Docker vocabulary.

### Technical explanation and walkthrough
The current system is a modular monolith: `app/main.py` owns startup, authentication, model lifecycle, and HTML routes; `app/domains.py` owns risk/LLMOps/RAG domain routes; `app/banking.py` owns ledger and banking routes. `compose.yaml` binds `data` and `artifacts`, exposes only localhost port 7005, uses a read-only root filesystem, tmpfs, dropped capabilities, limits, and a healthcheck. `app/main.py:385` serves `/` and `/banking` directly from source files.

### Architecture and flow
```mermaid
flowchart LR
  Browser --> FastAPI[FastAPI modular monolith]
  FastAPI --> Auth[Session and RBAC]
  FastAPI --> DB[(SQLite metadata/ledger/audit)]
  FastAPI --> Artifacts[(Local joblib artifacts)]
  FastAPI --> HTML[Static HTML/JS]
```
Request flow: browser → session cookie → dependency → route validation → SQLite/artifact operation → audit/event response.

### Lab — GUIDED / source-only
Inspect `compose.yaml`, `Dockerfile`, and the three app modules. Build a boundary table with component, data owner, failure mode, and production replacement. Expected result: localhost-only educational architecture is separated from the documented ECS/RDS/S3 reference design.

### Troubleshooting, security, trade-offs
Missing bind mounts fail readiness; SQLite is not horizontally scalable; local artifacts need integrity checks. The one-process design is easy to inspect and low-memory, but production needs managed storage, TLS, identity federation, backups, and canary rollback.

### Interview answers
**Why keep a modular monolith?** It preserves a small deployment and clear ownership while the domain is still learning-oriented. Split services only when scale, isolation, or operational ownership justifies it. **What changes in AWS?** Replace SQLite with RDS, local artifacts with signed S3 objects, local secrets with Secrets Manager/IAM, and localhost binding with private network ingress and TLS.

## Module 3 — Python, FastAPI, and API contracts

### Objectives and prerequisites
Explain imports, startup initialization, Pydantic validation, dependency injection, response codes, and isolated TestClient behavior. Prerequisites: Python functions and JSON.

### Technical explanation and walkthrough
`app/main.py:45` initializes tables and bootstrap state; `app/main.py:86-96` defines request models and validation constraints; `app/main.py:98-105` resolves principals and admin roles; `app/domains.py:35-50` repeats the domain dependency boundary for domain routes. A valid authenticated request returns data; missing session returns 401; wrong role returns 403; malformed fields return 422.

### Diagram and data flow
```mermaid
sequenceDiagram
  Client->>FastAPI: JSON request + cookie
  FastAPI->>Pydantic: parse and validate
  FastAPI->>Depends: resolve principal/admin
  Depends-->>FastAPI: user or HTTP error
  FastAPI->>SQLite: execute bounded query
  FastAPI-->>Client: typed JSON/status
```

### Lab — SIMULATED
Use the isolated TestClient tests to send an unauthenticated request, a valid request, an invalid payload, and a normal-user request to an admin route. Expected result: 401/200/422/403 are distinguishable and no live database is touched.

### Troubleshooting, security, trade-offs
Global module paths can leak test state if fixtures do not reset `DATA`, `ART`, and `DB`; the current tests explicitly isolate them. Pydantic bounds prevent malformed financial/model inputs, but production still needs CSRF, rate limits, TLS, and centralized observability.

### Interview answers
**Why dependency injection?** It centralizes auth policy and makes route tests deterministic. **Why return generic auth errors?** Avoid user/role enumeration. **What is the production gap?** The local app uses a synchronous process and SQLite rather than independently scalable API and persistence tiers.

## Module 4 — synthetic banking data and feature engineering

### Objectives and prerequisites
Explain synthetic labels, feature vectors, transaction ownership, leakage, and privacy boundaries. Prerequisites: basic statistics and arrays.

### Technical explanation and walkthrough
`app/main.py:219` `synthetic()` produces reproducible amount, hour, velocity, risk, distance, and imbalanced labels. `app/main.py:93` validates transaction input bounds. `app/banking.py` stores synthetic accounts and integer-minor ledger values while applying ownership/staff checks. The dataset is deliberately educational, not evidence of production fraud performance.

### Diagram and data flow
```mermaid
flowchart LR
  Seed[Seeded RNG] --> Features[Amount/hour/velocity/risk/distance]
  Features --> Labels[Synthetic label generation]
  Features --> Model[Training/scoring]
  User[Authenticated user] --> Ownership[Account ownership check]
  Ownership --> Ledger[(Integer-minor ledger)]
```

### Lab — SIMULATED
Generate a small synthetic sample in an isolated test and inspect shape, label rate, and deterministic equality for the same seed. Separately trace a customer account request to the ownership check. Expected result: repeated seeds match and cross-user records are not returned.

### Troubleshooting, security, trade-offs
Synthetic labels can hide real-world leakage and calibration problems. Never place secrets or real customer data in the feature vector. Integer minor units avoid floating-point ledger drift; the local dataset still lacks real feature lineage and delayed labels.

### Interview answers
**Why a seed?** Reproducible educational evidence. **What is leakage?** A feature derived from an outcome or future event that would not exist at decision time. **How productionizes?** Governed feature definitions, temporal joins, privacy classification, lineage, and out-of-time validation.
