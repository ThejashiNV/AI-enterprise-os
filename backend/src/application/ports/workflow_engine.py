"""Port: the control plane starts/controls missions through this
abstraction; the Temporal implementation lives in infrastructure/temporal.
"""

from abc import ABC, abstractmethod


class WorkflowEngine(ABC):
    @abstractmethod
    async def start_mission(
        self,
        *,
        run_id: str,
        mission_id: str,
        prompt: str,
        require_approval: bool,
    ) -> str:
        """Start a mission workflow; returns the workflow id."""

    @abstractmethod
    async def signal_approval(self, workflow_id: str, decision: str, note: str) -> None: ...

    @abstractmethod
    async def signal_cancel(self, workflow_id: str, reason: str) -> None: ...

    @abstractmethod
    async def get_state(self, workflow_id: str) -> dict: ...
