# Learning Lab curriculum and authoring standard

## Technical-first teaching standard

The application is a worked example, not the curriculum boundary. Lead with the engineering concept, then trace the relevant AWS_BANK implementation and state what is absent. A source excerpt is evidence for one code path; it is not a substitute for the explanation.

For each lesson explain the problem and consequence of failure; define new terms; show an architecture/workflow diagram; walk the request, data, identity, and state flow; explain why this algorithm/service/library fits and when alternatives fit better; give a worked example or configuration with its parameters; identify security and operational controls; cover failure, monitoring, cost, release, and rollback; finish with interview questions and model answers. Keep hands-on exercises optional and separate from the reading sequence.

For AI module selection, begin with a deterministic baseline and choose the least complex approach that meets an agreed quality, privacy, latency, availability, and cost gate. A prompt is not an authorization control. Treat user and retrieved text as untrusted; enforce identity and ACLs before context assembly; cite or abstain; validate outputs; keep sensitive tools outside the model; require approval for consequential actions; and test prompt injection and leakage. Explain that layered controls reduce and expose hallucination risk but cannot guarantee truth.

## Code-walkthrough teaching standard

Put the technical concept before the code. Show the exact source symbol and path, then explain the input/contract, each validation or policy guard, the transformation/algorithm, adapter or state change, return value, and failure branch. Follow the caller into the next component when the concept spans multiple files. Finish with two explicit statements: **how AWS_BANK uses this technique** and **what it does not implement or prove**. Label actual source, test-only snippets, and future reference code separately; never present a cloud example as current application code.

For hallucination lessons, distinguish generation error from retrieval error. State whether an LLM is actually called; whether context is authorized, retrieved, and delimited; whether citations are checked against supporting spans; when the system abstains; and which evaluation exercises real model outputs. A deterministic canned answer avoids generative hallucination only because no model generates it; a keyword match, nonzero retrieval score, prefix-based `grounded` flag, temperature of zero, or small fixed security set is not factual verification. Identify those exact boundaries in the application and describe the additional controls a production model call would need.

Classify every statement as **implemented**, **simulated**, **conceptual**, **prepared but not applied**, **deployed**, or **not verified**. Current AWS_BANK’s local gateway is offline by default and does not call Bedrock. `infra/aws` prepares a single EC2 design; the separate ECS/Fargate + RDS runbook is a future target. Do not imply cloud deployment, Bedrock invocation, or an MLflow Model Registry without direct runtime evidence.

## Each lesson must include
Problem statement → business example → simple explanation → technical theory → why this model/library was selected → alternatives and tradeoffs → architecture diagram → step-by-step request/data flow → actual source file/function → run-it-yourself exercise → expected output → failure modes → production controls → interview Q&A → references and further reading. Admin edits persist in SQLite. The source-grounded course map and capstone are in `docs/23_LEARNING_LAB_COURSE.md`; the database lessons remain editable starter content and do not claim completion of every exercise.

## Curriculum (planned lesson depth)
1. Fraud domain: imbalanced labels, delayed outcomes, cost of false alerts, leakage.
2. Feature engineering: time windows, velocity, categorical encoding, privacy.
3. Model selection: LogisticRegression vs RandomForest vs XGBoost vs neural nets; cost and explainability.
4. Training lifecycle: train/validation/test, stratification vs temporal splits, cross-validation.
5. Evaluation: confusion matrix, precision/recall, PR-AUC, calibration, cost matrix, threshold.
6. MLflow: experiment/run/artifact/parameter/metric, model registry and aliases.
7. Drift: PSI, KS, JS divergence, Evidently, concept drift, delayed labels.
8. Retraining: trigger policy, labels, champion/challenger, canary, rollback.
9. Governance: approval, model cards, audit, validation, regulatory controls.
10. AWS: ECR, ECS, ALB, RDS, S3, CloudWatch, Bedrock and IAM boundaries.
11. LLMOps: gateway, prompt/version registry, evaluation, grounding, LLM-as-judge caveats.
12. Agentic HITL: durable state, checkpoints, approval, resume and idempotency.
13. Incident exercises: false positive spike, drift alert, corrupted artifact, rollback.

## Concrete teaching example
When amount PSI crosses threshold: inspect `drift_check()` in `app/main.py`; understand why the reference distribution is generated with seed 42 and current with seed 99; review histogram quantile bins in `psi()`; compare shift=0 and shift=0.8; explain why alert ≠ model failure; propose a label-based backtest; train candidate and explicitly promote after review. Show what would differ at a bank with Kafka streams, feature store and independent validation.
