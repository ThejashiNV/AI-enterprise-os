# ADR-0002: Temporal determinism boundary

Status: Accepted

## Context
Temporal replays workflow code to reconstruct state. Any non-determinism
in workflow code (time, random, IO, network, LLM calls) breaks replay.

## Decision
Workflow code (`src/worker/workflows`) contains orchestration only. All
non-determinism — LLM calls, DB writes, HTTP, time, randomness — lives in
activities (`src/worker/activities`). Workflows import no IO.

## Consequences
- Workflows are replay-safe and crash-resumable.
- All side effects are idempotent activities keyed by step id.
