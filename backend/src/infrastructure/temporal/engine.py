"""Temporal implementation of the WorkflowEngine port."""

from temporalio.service import RPCError

from src.application.ports import WorkflowEngine
from src.config import get_settings

from .client import connect


class TemporalWorkflowEngine(WorkflowEngine):
    async def start_mission(
        self, *, run_id: str, mission_id: str, prompt: str, require_approval: bool
    ) -> str:
        client = await connect()
        workflow_id = f"mission-{run_id}"
        await client.start_workflow(
            "MissionWorkflow",
            {
                "run_id": run_id,
                "mission_id": mission_id,
                "prompt": prompt,
                "require_approval": require_approval,
            },
            id=workflow_id,
            task_queue=get_settings().temporal_task_queue,
        )
        return workflow_id

    async def signal_approval(self, workflow_id: str, decision: str, note: str) -> None:
        client = await connect()
        handle = client.get_workflow_handle(workflow_id)
        await handle.signal("approve_gate", args=[decision, note])

    async def signal_cancel(self, workflow_id: str, reason: str) -> None:
        client = await connect()
        handle = client.get_workflow_handle(workflow_id)
        await handle.signal("cancel", args=[reason])

    async def get_state(self, workflow_id: str) -> dict:
        client = await connect()
        handle = client.get_workflow_handle(workflow_id)
        try:
            return await handle.query("get_state")
        except RPCError:
            # Workflow history aged out / unreachable — caller falls back to DB.
            return {}
