# Batch 5 — agents, governance, and capstone

## Module 13 — agentic AI and HITL

### Objectives and prerequisites
Distinguish a bounded state-machine simulation from an autonomous agent; design approval, idempotency, and recovery boundaries. Prerequisites: RBAC, AML maker-checker, and gateway safety.

### Technical explanation and walkthrough
`app/domains.py:182` `agent_eval()` evaluates synthetic planned/awaiting-human/denied/recovered states with zero unauthorized tool execution. Banking routes in `app/banking.py` enforce role and ownership directly; the AI gateway has no arbitrary SQL, shell, transfer, or model-promotion tool. LangGraph is reference-only, not installed or implemented.

### Diagram and flow
```mermaid
stateDiagram-v2
  Planned --> AwaitingHuman: sensitive intent
  AwaitingHuman --> Approved: distinct reviewer
  AwaitingHuman --> Denied: policy/user denial
  Approved --> Executed: authorized bounded tool
  Executed --> Completed
  Executed --> AwaitingHuman: failure/recovery
```

### Lab — CONCEPTUAL
Review the synthetic state cases and explain why `tool_executions` stays zero for unauthorized actions. Expected result: human approval is a state transition, not a prompt instruction.

### Troubleshooting, security, trade-offs
Retries can duplicate side effects without idempotency. Durable agents require checkpoint storage, timeout recovery, authorization rechecks, and audit. The local simulation intentionally avoids external tools and money movement.

### Interview answers
**Why HITL?** A model cannot grant itself authority. **How prevent replay?** Idempotency keys, durable state, transaction boundaries, and rechecking policy at execution time. **Why not LangGraph now?** It would add architecture before a justified workflow exists.

## Module 14 — AI governance and enterprise architecture interviews

### Objectives and prerequisites
Classify implemented, simulated, conceptual, and blocked controls; defend an architecture decision and a release boundary. Prerequisites: all prior tracks.

### Technical explanation and walkthrough
`docs/18_RELEASE_GATES.md` lists security, model-risk, and deployment gates. `docs/20_BACKLOG.md` records future controls. `app/index.html` exposes governance language and explicit offline/provider boundaries. The checkpoint maintains independent source, real-provider, local deployment, post-deployment, and AWS statuses.

### Diagram and flow
```mermaid
flowchart LR
  Requirement --> Evidence[Source/test evidence]
  Evidence --> Risk[Residual risk register]
  Risk --> Decision[GO/PARTIAL/NO-GO]
  Decision --> Approval[Owner/architecture approval]
  Approval --> Release[Only approved release action]
```

### Lab — GUIDED
Take one feature—BYOK, browser UI, or AWS deployment—and classify it across the five independent acceptance statuses. Expected result: no mocked test is labeled real provider or deployed acceptance.

### Troubleshooting, security, trade-offs
Overstating a demo as a production control is a governance defect. Architecture records should state assumptions, alternatives, cost, failure handling, and approval dependency.

### Interview answers
**What is a trustworthy AI release?** One with evidence, known limitations, access control, audit, rollback, cost, and an owner-approved risk decision. **How handle uncertainty?** Record it as PARTIAL/BLOCKED rather than hiding it behind a green health check.

## Module 15 — capstone source acceptance review

### Objectives and prerequisites
Produce a reproducible source-only release review covering auth, banking, model lifecycle, RAG, AI safety, learning progress, and deployment boundaries. Prerequisites: all modules.

### Technical explanation and walkthrough
Use `learning_academy_hardening_logs/CHECKPOINT.json`, `17_TEST_RESULTS.md`, `20_DEFECT_TRACKER.md`, and `22_FINAL_ACCEPTANCE.md` as the evidence package. The capstone must preserve separate statuses and cite actual commands. It must not claim Docker/browser/AWS results that were not executed.

### Diagram and flow
```mermaid
flowchart TD
  Source[Source + tests] --> Security[Security scan]
  Source --> Curriculum[Module evidence]
  Source --> Regression[Regression suite]
  Security --> Decision[Source acceptance]
  Curriculum --> Decision
  Regression --> Decision
  Decision -->|partial| Pending[Approval/deployment-dependent actions]
```

### Lab — GUIDED / synthetic only
Assemble a report with command, exit code, count, evidence path, defect, and next action. Expected result: current evidence reports 52 passed/5 skipped, real provider NOT VERIFIED, Docker/AWS NOT PERFORMED, and remaining defects explicitly listed.

### Troubleshooting, security, trade-offs
If a browser test needs a new image, mark it deployment-dependent. If a provider credential is unavailable, do not substitute a fake real response. If a module references a nonexistent symbol, correct the reference before marking it complete.

### Interview answers
**When is source acceptance GO?** Only when the agreed source scope and applicable tests pass, with no unresolved critical/high issues, while deployment statuses remain separate. **What is the correct current decision?** PARTIAL because secure BYOK rotation, real provider verification, browser/render validation, and remaining release controls are outstanding.
