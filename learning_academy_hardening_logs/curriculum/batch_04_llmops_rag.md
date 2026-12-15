# Batch 4 — LLMOps, BYOK, and retrieval

## Module 11 — provider abstraction and environment BYOK

### Objectives and prerequisites
Trace provider selection, masked readiness, environment-only key resolution, and safe failure paths. Prerequisites: Module 10 and admin RBAC.

### Technical explanation and walkthrough
`app/genai.py:79` resolves `OPENAI_API_KEY` only at request time and never stores it; `provider_status()` reports only booleans/source. `app/domains.py` protects provider routes with `admin`. `AWS_BANK_ENABLE_EXTERNAL_INFERENCE=true` is a separate explicit policy gate. Persistent rotation/revocation requires an approved secret manager and remains pending.

### Diagram and flow
```mermaid
flowchart LR
  Admin --> Status[Admin provider status]
  Env[Process environment/IAM] --> Resolver[Server-side resolver]
  Resolver --> Adapter[OpenAI-compatible adapter]
  Adapter --> Policy{Explicit enable flag?}
  Policy -->|no| Deny[503 safe denial]
  Policy -->|yes| Provider[External provider, not called in tests]
```

### Lab — SIMULATED
Run mocked adapter tests with a fake key and fake transport; run missing-key and policy-disabled tests. Expected result: values are never returned, logged, or persisted; no external request occurs.

### Troubleshooting, security, trade-offs
Environment secrets are acceptable only as an interim local mechanism; process environment rotation is operationally weak and not auditable enough for production. Never replace it with plaintext SQLite or custom encryption.

### Interview answers
**How do you rotate securely?** Use a managed secret manager, versioned secret, IAM policy, short-lived access, audit, staged replacement, revocation, and rollback. **Why not implement that here?** Provisioning a cloud secret manager is outside source-only authorization.

## Module 12 — RAG and evaluation

### Objectives and prerequisites
Explain lexical retrieval, citations, abstention, Recall@K, MRR, safety cases, and the boundary from future vector RAG. Prerequisites: Module 10.

### Technical explanation and walkthrough
`app/domains.py:152` tokenizes lesson text and ranks overlap; `rag_query()` returns local citations or abstains; `rag_eval()` measures synthetic golden cases; `security_eval()` checks secret leakage and unauthorized tool claims. This is lexical retrieval over curated SQLite lessons, not a vector database or external corpus.

### Diagram and flow
```mermaid
flowchart LR
  Question --> Tokens[Normalized tokens]
  Tokens --> Lessons[(Curated lesson corpus)]
  Lessons --> Rank[Overlap ranking]
  Rank -->|evidence| Citations[Citations + answer]
  Rank -->|insufficient| Abstain[Abstention]
  Citations --> Audit[Bounded audit metadata]
```

### Lab — SIMULATED
Query a known MLflow question and an unknown question through isolated tests; inspect citations and abstention. Expected result: known questions have local evidence and unknown questions do not fabricate an answer.

### Troubleshooting, security, trade-offs
Lexical ranking is cheap and inspectable but weak for synonyms and scale. Vector retrieval would need embedding lifecycle, access filtering, evaluation, and cost controls. Never treat citations as regulatory advice.

### Interview answers
**What is abstention?** Refusing to answer when evidence is insufficient. **Why measure MRR?** It rewards retrieving the relevant document early. **What is missing?** Semantic retrieval, document ACLs, freshness, and production-scale evaluation.
