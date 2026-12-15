# Representative module: MLOps lifecycle and governed promotion

Status: **SOURCE-VALIDATED REPRESENTATIVE MODULE**

## Learning objectives

By the end, a learner can trace synthetic data through training, evaluation, artifact storage, human promotion, inference, and drift monitoring; identify where authorization and audit apply; and explain why a drift alert is not proof of model failure.

## Prerequisites

- Basic Python functions and HTTP/JSON concepts.
- Familiarity with a binary classifier and train/test separation.
- Read-only access to the AWS_BANK source; use synthetic data only.

## Beginner explanation

MLOps is the operating discipline around a model after someone writes the algorithm. AWS_BANK treats a trained model as a candidate first. It must have metrics, an artifact, and an explicit administrator approval before scoring. Later, monitoring can signal that input behavior changed. The signal starts an investigation; it does not automatically retrain or promote a model.

## Engineer walkthrough

1. `app/main.py:219` `synthetic()` creates reproducible synthetic features and labels with a seed, shift, and row count.
2. `app/main.py:244` `train()` fits the CPU-oriented LogisticRegression pipeline, computes precision/recall/F1/PR-AUC, saves a versioned artifact, and records a candidate row.
3. `app/domains.py:123` `active_model_eval()` evaluates a promoted artifact against a synthetic holdout and applies the stored quality gate.
4. `app/main.py:285` `promote()` requires artifact verification, candidate state, fresh evaluation evidence, and a passing gate before making exactly one version active.
5. `app/main.py:340` `score()` uses the active version only; it does not train or promote.
6. `app/main.py:347` `psi()` and `app/main.py:355` `drift_check()` compare distributions and persist an alert with a next action. Labels are required to prove performance degradation.

## Component diagram

```mermaid
flowchart LR
  B[Browser] --> A[FastAPI authenticated route]
  A --> T[synthetic/train]
  T --> C[(candidate metadata)]
  T --> M[(versioned joblib artifact)]
  C --> E[active_model_eval quality gate]
  E --> P[admin promote]
  P --> S[active model]
  S --> I[score]
  I --> D[drift_check / PSI]
  D --> R[review and labeled investigation]
```

## Sequence and data flow

```mermaid
sequenceDiagram
  participant Admin
  participant API
  participant SQLite
  participant Artifacts
  Admin->>API: POST /api/admin/train
  API->>SQLite: allocate candidate version
  API->>Artifacts: save verified model artifact
  API->>SQLite: persist metrics and candidate status
  Admin->>API: POST /api/admin/evals/run
  API->>SQLite: persist evaluation evidence
  Admin->>API: POST /api/admin/models/{version}/promote
  API->>SQLite: verify gate and update active state
  API-->>Admin: active version
```

## Parameters and configuration

- `synthetic(seed=42, shift=0.0, n=2000)`: deterministic dataset controls.
- `train()`: fixed random state, stratified split, balanced LogisticRegression, and versioned artifact storage.
- `promote(version)`: requires candidate status, artifact integrity, current thresholds, and a passing evaluation.
- `drift_check(shift=0.8)`: bounded distribution simulation and persisted PSI evidence.
- Runtime limits are defined in `compose.yaml`; production claims require separate infrastructure controls.

## Security, performance, and cost

- Training, evaluation, promotion, and drift checks require the admin dependency; read-only scoring requires an authenticated principal.
- Artifacts are local and must not be supplied by untrusted users. Audit rows preserve actor/action metadata without secrets.
- The design is CPU-first and synchronous for a small educational workload. Production would require queues, managed relational storage, signed artifacts, object storage, independent validation, and capacity testing.
- The local flow has no provider cost. External AI calls are disabled by policy in `app/genai.py`.

## Failure modes and troubleshooting

- No active model: scoring returns a controlled conflict; train and complete the evidence gate first.
- Missing/unverified artifact: promotion is rejected and an audit event records the reason.
- Stale or failed quality gate: promotion remains blocked until fresh evidence is produced.
- Drift alert: inspect labels and model performance; do not equate PSI with accuracy failure.
- SQLite lock or concurrent training: respect the application’s transaction and training lock boundaries.

## Practical lab — SIMULATED / READ-ONLY

Use isolated test data only. Do not run against the live container or persistent database.

1. Read the functions above and draw the component flow.
2. Run the isolated model-governance tests.
3. Identify the assertion proving candidate promotion needs evaluation evidence.
4. Explain why a drift alert does not trigger automatic promotion.

Expected evidence: the isolated test suite passes; source references resolve; no cloud, external provider, live database, or financial action is invoked.

## Knowledge check

1. Why is a candidate separate from an active model?  
   **Answer:** It creates a review boundary so unapproved artifacts cannot serve decisions.
2. What does PSI establish?  
   **Answer:** A distribution difference for the measured feature; it does not establish performance degradation.
3. Why retain audit metadata?  
   **Answer:** To correlate actor, action, version, evidence, and outcome during review and rollback.

## Interview questions and model answers

**Q: How would you productionize this lifecycle?**  
Use a streaming or batch feature pipeline, immutable dataset lineage, temporal validation, an independent model-risk gate, signed artifacts in object storage, a managed registry, human approval, canary rollout, observability, rollback, and disaster recovery. Keep SQLite only for local education.

**Q: What is the main limitation of this baseline?**  
The data is synthetic, labels are generated rather than delayed real outcomes, the registry is local SQLite, and the quality checks are not regulatory validation. Those limits are explicit in the source and course material.

**Q: Where would GenAI fit safely?**  
As a bounded explanation/tutor layer behind the shared gateway, using authorized synthetic context and read-only outputs. It must not promote models, execute transfers, or override approval gates.

## Takeaways

The verified control chain is candidate → evidence → human approval → active model → scoring → monitoring → investigation. The implementation is educational and source-grounded, not a production banking control plane.
