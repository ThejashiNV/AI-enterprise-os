# ADR-0001: Three-plane split (control / execution / data)

Status: Accepted

## Context
The platform runs request-bound API traffic and long-running, token-heavy
agent missions. These have different scaling and failure characteristics.

## Decision
Separate the system into a control plane (API/auth), an execution plane
(Temporal workflows + agent workers), and a data plane (Postgres, vector
store, object storage). Planes communicate only via API, Temporal task
queues, or the event/outbox — never by direct in-process import.

## Consequences
- A runaway mission cannot take down the dashboards-serving API.
- Each plane scales independently.
- Costs a small amount of indirection (ports/adapters) up front.
