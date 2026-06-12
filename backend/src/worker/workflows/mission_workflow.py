"""MissionWorkflow — durable orchestration of an agent mission.

Deterministic per ADR-0002: no IO, time, or randomness here. All side
effects are activities referenced by name (keeps DB/LLM code out of the
workflow sandbox). Linear DAG for M3; fan-out comes later.

Control surface:
  - signal `approve_gate(decision, note)` — resumes the approval gate
  - signal `cancel(reason)` — best-effort cancellation between steps
  - query  `get_state()` — node statuses for the Live View (survives replay)
"""

from datetime import timedelta

from temporalio import workflow
from temporalio.common import RetryPolicy

_AGENTS = ["planner", "researcher", "writer", "critic"]
_ACT_TIMEOUT = timedelta(seconds=60)
_RETRY = RetryPolicy(maximum_attempts=3)


@workflow.defn(name="MissionWorkflow")
class MissionWorkflow:
    def __init__(self) -> None:
        self._status = "PLANNING"
        self._nodes = [{"agent": a, "status": "pending"} for a in _AGENTS]
        self._decision: str | None = None
        self._note: str = ""
        self._cancelled = False

    def _set_node(self, agent: str, status: str) -> None:
        for n in self._nodes:
            if n["agent"] == agent:
                n["status"] = status

    @workflow.run
    async def run(self, args: dict) -> dict:
        run_id = args["run_id"]
        mission_id = args["mission_id"]
        require_approval = args.get("require_approval", True)

        await workflow.execute_activity(
            "start_run",
            {"run_id": run_id, "mission_id": mission_id, "workflow_id": workflow.info().workflow_id},
            start_to_close_timeout=_ACT_TIMEOUT,
            retry_policy=_RETRY,
        )
        self._status = "RUNNING"

        upstream = ""
        for seq, agent in enumerate(_AGENTS):
            if self._cancelled:
                return await self._fail(run_id, mission_id, "cancelled")
            self._set_node(agent, "running")
            upstream = await workflow.execute_activity(
                "execute_agent",
                {
                    "run_id": run_id,
                    "agent_type": agent,
                    "prompt": args["prompt"],
                    "upstream": upstream,
                    "seq": seq,
                },
                start_to_close_timeout=_ACT_TIMEOUT,
                retry_policy=_RETRY,
            )
            self._set_node(agent, "done")

        if require_approval:
            self._status = "AWAITING_APPROVAL"
            await workflow.execute_activity(
                "create_gate",
                {"run_id": run_id, "mission_id": mission_id},
                start_to_close_timeout=_ACT_TIMEOUT,
                retry_policy=_RETRY,
            )
            await workflow.wait_condition(
                lambda: self._decision is not None or self._cancelled
            )
            decision = "reject" if self._cancelled else (self._decision or "reject")
            await workflow.execute_activity(
                "resolve_gate",
                {"run_id": run_id, "decision": decision, "note": self._note},
                start_to_close_timeout=_ACT_TIMEOUT,
                retry_policy=_RETRY,
            )
            if decision != "approve":
                return await self._fail(run_id, mission_id, "rejected")

        self._status = "REVIEWING"
        report = f"# Mission Report\n\n{upstream}\n"
        await workflow.execute_activity(
            "finish",
            {
                "run_id": run_id,
                "mission_id": mission_id,
                "status": "COMPLETED",
                "mission_status": "COMPLETED",
                "result": report,
            },
            start_to_close_timeout=_ACT_TIMEOUT,
            retry_policy=_RETRY,
        )
        self._status = "COMPLETED"
        return {"status": "COMPLETED"}

    async def _fail(self, run_id: str, mission_id: str, reason: str) -> dict:
        await workflow.execute_activity(
            "finish",
            {
                "run_id": run_id,
                "mission_id": mission_id,
                "status": "FAILED",
                "mission_status": "FAILED" if reason != "cancelled" else "CANCELLED",
                "result": None,
            },
            start_to_close_timeout=_ACT_TIMEOUT,
            retry_policy=_RETRY,
        )
        self._status = "FAILED" if reason != "cancelled" else "CANCELLED"
        return {"status": self._status, "reason": reason}

    @workflow.signal
    def approve_gate(self, decision: str, note: str = "") -> None:
        self._decision = decision
        self._note = note

    @workflow.signal
    def cancel(self, reason: str = "") -> None:
        self._cancelled = True

    @workflow.query
    def get_state(self) -> dict:
        return {"status": self._status, "nodes": self._nodes}
