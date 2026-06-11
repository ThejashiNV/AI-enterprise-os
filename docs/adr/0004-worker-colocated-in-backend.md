# ADR-0004: Worker co-located in the backend package (for now)

Status: Accepted

## Context
The target architecture has a separate `apps/worker` deployable. Splitting
it now adds packaging overhead before the first demo exists.

## Decision
The Temporal worker runs as a second entrypoint inside `backend`
(`python -m src.worker.run`), sharing the framework-free `src/domain` and
`src/infrastructure` code with the API.

## Consequences
- Smallest path to the first end-to-end demo.
- Because the domain layer is framework-free, extracting the worker into
  its own service later is a packaging change, not a rewrite.
