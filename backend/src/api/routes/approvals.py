"""Approval inbox + decision. Deciding sends a Temporal signal that
resumes the paused MissionWorkflow.
"""

from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from src.api.deps import PrincipalDep, WorkflowEngineDep
from src.infrastructure.persistence import execution_store as store

router = APIRouter(prefix="/approvals", tags=["approvals"])


class Decision(BaseModel):
    decision: str  # "approve" | "reject"
    note: str = ""


@router.get("")
def list_approvals(principal: PrincipalDep) -> list[dict]:
    return store.list_pending_approvals(principal.org_id)


@router.post("/{approval_id}/decide")
async def decide(
    approval_id: UUID,
    body: Decision,
    principal: PrincipalDep,
    engine: WorkflowEngineDep,
) -> dict:
    if body.decision not in {"approve", "reject"}:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "decision must be approve/reject")
    ctx = store.get_approval_context(principal.org_id, approval_id)
    if ctx is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Approval not found")
    if ctx["status"] != "PENDING":
        raise HTTPException(status.HTTP_409_CONFLICT, f"Approval already {ctx['status']}")
    await engine.signal_approval(ctx["workflow_id"], body.decision, body.note)
    return {"ok": True}
