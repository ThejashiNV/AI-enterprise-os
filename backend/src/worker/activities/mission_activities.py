"""Mission activities — all side effects live here (ADR-0002).

For M3 the agent activities return canned output (stub-first, ADR-0003);
M4 swaps `_stub_agent_output` for real model calls. IDs cross the
workflow/activity boundary as strings (JSON-safe) and are parsed here.
"""

from uuid import UUID

from temporalio import activity

from src.infrastructure.persistence import execution_store as store

# Human-readable canned output per agent, so the Live View shows believable
# content before real LLMs arrive in M4.
_CANNED: dict[str, str] = {
    "planner": "Plan: research → write → critique → review. 4 steps, linear.",
    "researcher": (
        "Found notable Indian EV startups: Ather Energy, Ola Electric, "
        "Euler Motors, Ultraviolette, BluSmart. Segments: 2W, 3W, fleet."
    ),
    "writer": (
        "# Indian EV Startups — Brief\n\n"
        "Ather and Ola lead two-wheelers; Euler targets commercial 3W; "
        "Ultraviolette pursues performance motorcycles; BluSmart runs an "
        "all-EV ride fleet. Capital is concentrating in 2W and last-mile."
    ),
    "critic": "Verdict: PASS. Coverage adequate, claims sourced, structure clear.",
}


def _stub_agent_output(agent_type: str, prompt: str, upstream: str) -> str:
    return _CANNED.get(agent_type, f"[{agent_type}] processed: {prompt[:80]}")


@activity.defn(name="start_run")
def start_run(arg: dict) -> None:
    run_id = UUID(arg["run_id"])
    store.create_run(run_id, UUID(arg["mission_id"]), arg["workflow_id"])
    store.set_mission_status(UUID(arg["mission_id"]), "RUNNING")
    store.record_event(run_id, "mission_started", "Mission started")


@activity.defn(name="execute_agent")
def execute_agent(arg: dict) -> str:
    """Run one agent step (stub), persist it, emit an event, return output."""
    run_id = UUID(arg["run_id"])
    agent_type = arg["agent_type"]
    output = _stub_agent_output(agent_type, arg["prompt"], arg.get("upstream", ""))
    store.record_step(run_id, agent_type, output, arg["seq"])
    store.record_event(run_id, "agent_step", f"{agent_type}: completed")
    return output


@activity.defn(name="create_gate")
def create_gate(arg: dict) -> str:
    run_id = UUID(arg["run_id"])
    approval_id = store.create_approval(run_id)
    store.set_mission_status(UUID(arg["mission_id"]), "AWAITING_APPROVAL")
    store.record_event(run_id, "approval_requested", "Approval required before publish")
    return approval_id


@activity.defn(name="resolve_gate")
def resolve_gate(arg: dict) -> None:
    run_id = UUID(arg["run_id"])
    store.resolve_approval(run_id, arg["decision"], arg.get("note"))
    store.record_event(run_id, "approval_resolved", f"Approval {arg['decision']}")


@activity.defn(name="finish")
def finish(arg: dict) -> None:
    run_id = UUID(arg["run_id"])
    store.complete_run(run_id, arg["status"], arg.get("result"))
    store.set_mission_status(UUID(arg["mission_id"]), arg["mission_status"])
    store.record_event(run_id, "mission_finished", f"Mission {arg['status']}")


ALL_ACTIVITIES = [start_run, execute_agent, create_gate, resolve_gate, finish]
