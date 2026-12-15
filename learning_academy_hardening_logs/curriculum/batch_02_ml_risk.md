# Batch 2 — ML and risk

## Module 5 — model selection and evaluation

### Objectives and prerequisites
Explain LogisticRegression selection, imbalanced metrics, thresholds, calibration, and quality gates. Prerequisites: Module 4 and binary classification.

### Technical explanation and walkthrough
`app/main.py:244` trains a balanced LogisticRegression pipeline with a stratified split and records precision, recall, F1, PR-AUC, sample count, and fraud rate. `app/domains.py:123` evaluates an active artifact on synthetic holdout data and applies recall/FPR thresholds. The 0.5 decision threshold is an instructional default, not an approved lending/fraud threshold.

### Diagram and data flow
```mermaid
flowchart LR
  Data --> Split[Stratified split]
  Split --> Fit[Balanced LogisticRegression]
  Fit --> Metrics[Precision/recall/F1/PR-AUC]
  Metrics --> Gate[Recall/FPR quality gate]
  Gate -->|pass| Review[Human review]
  Gate -->|fail| Block[Promotion blocked]
```

### Lab — SIMULATED
Read the model-governance tests and compare precision/recall trade-offs. Identify the assertion that blocks promotion without fresh evaluation evidence. Expected result: metrics are treated as evidence, not as a claim of production validity.

### Troubleshooting, security, trade-offs
Accuracy is misleading for rare fraud. A linear model is fast and explainable but misses nonlinear interactions; challengers must earn promotion with comparable data, cost, calibration, and governance evidence. Artifacts must be integrity-checked before use.

### Interview answers
**Why PR-AUC?** It focuses on ranking quality under class imbalance. **Why not auto-promote?** Model risk requires human approval and rollback evidence. **What is still missing?** Real labels, temporal validation, fairness analysis, and independent validation.

## Module 6 — credit risk and AML workflows

### Objectives and prerequisites
Distinguish the credit heuristic from PD and trace AML signal → case → independent review. Prerequisites: auth/RBAC and risk vocabulary.

### Technical explanation and walkthrough
`app/domains.py:credit` computes a transparent risk index and explicitly disclaims calibrated lending use. `app/domains.py:aml` applies synthetic rules for amount, velocity, geography, and customer age and persists a pending case. `app/domains.py:review` rejects self-review, enforcing maker-checker separation. `app/banking.py` applies ownership and staff access boundaries to banking data.

### Diagram and data flow
```mermaid
sequenceDiagram
  User->>API: POST /api/aml/screen
  API->>Rules: amount/velocity/age rules
  Rules->>Cases: persist pending case
  Reviewer->>API: POST /api/cases/{id}/review
  API->>Cases: reject requester self-approval
  API-->>Reviewer: approved/rejected + audit
```

### Lab — GUIDED / synthetic only
Trace a synthetic alert and identify requester/reviewer identities. Do not use real sanctions data or transfer money. Expected result: same requester cannot approve their own case.

### Troubleshooting, security, trade-offs
Rule alerts are not sanctions screening; false positives require analyst workflows. Credit output is not PD/LGD/EAD. Keep AI read-only and require human approval for any future sensitive action.

### Interview answers
**Why maker-checker?** It separates initiation and approval. **What would production add?** CDD, sanctions/watchlists, case evidence retention, model validation, adverse-action explanations, and regulatory controls.

## Module 7 — training, registry, rollback, and drift

### Objectives and prerequisites
Operate a candidate/active/archived lifecycle and interpret PSI without confusing drift with performance. Prerequisites: Module 5.

### Technical explanation and walkthrough
`app/main.py:244` creates candidates; `app/main.py:285` promotes only verified candidates with fresh evidence; `app/main.py:311` rolls back historically approved artifacts; `app/main.py:347` computes PSI; `app/main.py:355` persists drift results and a next action. No automatic retraining or promotion is performed.

### Diagram and data flow
```mermaid
stateDiagram-v2
  [*] --> Candidate
  Candidate --> Active: evaluation + admin approval
  Active --> Archived: newer approval
  Archived --> Active: verified rollback
  Active --> Investigation: PSI alert
  Investigation --> Candidate: labeled retraining decision
```

### Lab — SIMULATED
Compare shift 0 and shift 0.8 source behavior and read the persisted next action. Expected result: drift creates review evidence, not an automatic model change.

### Troubleshooting, security, trade-offs
Stale evaluation thresholds block promotion. Missing artifacts block action. A local registry is explainable but not multi-instance; production needs signed artifacts, lineage, canary deployment, and independent approval.

### Interview answers
**What does rollback require?** An existing verified artifact and historical approval. **Why not retrain on alert?** Distribution change does not prove label or performance change and can amplify feedback loops.
