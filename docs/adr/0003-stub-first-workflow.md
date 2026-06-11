# ADR-0003: Stub-first workflow build order

Status: Accepted

## Context
Two unfamiliar risks land together in the first agent mission: Temporal's
determinism/signal/resume model, and LLM integration.

## Decision
Build the full MissionWorkflow (Plan → Research → Write → Critique →
Approval gate → Complete) with canned-output stub activities first, prove
signals + crash-resume, then swap stubs for real LLM activities.

## Consequences
- A resume failure is unambiguously a workflow bug, not a flaky model call.
- The workflow shape is frozen before LLM cost/latency enters the picture.
