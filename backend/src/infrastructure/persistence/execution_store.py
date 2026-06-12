"""Persistence operations for mission execution.

Used by Temporal activities (each call opens its own short-lived session)
and by the read APIs that power the Live View. Writes are idempotent
where activities may be retried.
"""

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, select

from src.domain import new_id

from .database import get_sessionmaker
from .models import (
    AgentStepModel,
    ApprovalModel,
    MissionEventModel,
    MissionModel,
    MissionRunModel,
)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def create_run(run_id: UUID, mission_id: UUID, workflow_id: str) -> None:
    s = get_sessionmaker()()
    try:
        if s.get(MissionRunModel, run_id) is None:
            s.add(
                MissionRunModel(
                    id=run_id,
                    mission_id=mission_id,
                    workflow_id=workflow_id,
                    status="RUNNING",
                )
            )
            s.commit()
    finally:
        s.close()


def set_mission_status(mission_id: UUID, status: str) -> None:
    s = get_sessionmaker()()
    try:
        m = s.get(MissionModel, mission_id)
        if m is not None:
            m.status = status
            s.commit()
    finally:
        s.close()


def record_step(run_id: UUID, agent_type: str, output_text: str, seq: int) -> None:
    """Idempotent per (run_id, agent_type): safe on activity retry."""
    s = get_sessionmaker()()
    try:
        existing = s.scalar(
            select(AgentStepModel).where(
                AgentStepModel.run_id == run_id, AgentStepModel.agent_type == agent_type
            )
        )
        if existing is None:
            s.add(
                AgentStepModel(
                    id=new_id(),
                    run_id=run_id,
                    agent_type=agent_type,
                    status="DONE",
                    output_text=output_text,
                    seq=seq,
                )
            )
            s.commit()
    finally:
        s.close()


def record_event(run_id: UUID, event_type: str, message: str) -> None:
    s = get_sessionmaker()()
    try:
        s.add(
            MissionEventModel(
                id=new_id(), run_id=run_id, event_type=event_type, message=message
            )
        )
        s.commit()
    finally:
        s.close()


def create_approval(run_id: UUID, gate_id: str = "publish") -> str:
    """Create (or return existing) pending approval for the gate."""
    s = get_sessionmaker()()
    try:
        existing = s.scalar(
            select(ApprovalModel).where(
                ApprovalModel.run_id == run_id, ApprovalModel.gate_id == gate_id
            )
        )
        if existing is not None:
            return str(existing.id)
        approval_id = new_id()
        s.add(ApprovalModel(id=approval_id, run_id=run_id, gate_id=gate_id, status="PENDING"))
        s.commit()
        return str(approval_id)
    finally:
        s.close()


def resolve_approval(run_id: UUID, decision: str, note: str | None) -> None:
    s = get_sessionmaker()()
    try:
        appr = s.scalar(select(ApprovalModel).where(ApprovalModel.run_id == run_id))
        if appr is not None and appr.status == "PENDING":
            appr.status = "APPROVED" if decision == "approve" else "REJECTED"
            appr.note = note
            appr.decided_at = _now()
            s.commit()
    finally:
        s.close()


def complete_run(run_id: UUID, status: str, result_text: str | None) -> None:
    s = get_sessionmaker()()
    try:
        run = s.get(MissionRunModel, run_id)
        if run is not None:
            run.status = status
            run.result_text = result_text
            run.ended_at = _now()
            s.commit()
    finally:
        s.close()


# ── Reads (Live View) ────────────────────────────────────
def list_runs(mission_id: UUID) -> list[dict]:
    s = get_sessionmaker()()
    try:
        rows = s.scalars(
            select(MissionRunModel)
            .where(MissionRunModel.mission_id == mission_id)
            .order_by(MissionRunModel.started_at.desc())
        )
        return [
            {"id": str(r.id), "workflow_id": r.workflow_id, "status": r.status}
            for r in rows
        ]
    finally:
        s.close()


def get_run_result(run_id: UUID) -> dict | None:
    s = get_sessionmaker()()
    try:
        run = s.get(MissionRunModel, run_id)
        if run is None:
            return None
        return {"status": run.status, "result_text": run.result_text}
    finally:
        s.close()


def list_events(run_id: UUID) -> list[dict]:
    s = get_sessionmaker()()
    try:
        rows = s.scalars(
            select(MissionEventModel)
            .where(MissionEventModel.run_id == run_id)
            .order_by(MissionEventModel.created_at.asc())
        )
        return [
            {
                "type": e.event_type,
                "message": e.message,
                "at": e.created_at.isoformat(),
            }
            for e in rows
        ]
    finally:
        s.close()


def list_pending_approvals(org_id: UUID) -> list[dict]:
    s = get_sessionmaker()()
    try:
        stmt = (
            select(ApprovalModel, MissionModel, MissionRunModel)
            .join(MissionRunModel, ApprovalModel.run_id == MissionRunModel.id)
            .join(MissionModel, MissionRunModel.mission_id == MissionModel.id)
            .where(MissionModel.org_id == org_id, ApprovalModel.status == "PENDING")
            .order_by(ApprovalModel.created_at.asc())
        )
        out = []
        for appr, mission, run in s.execute(stmt):
            out.append(
                {
                    "approval_id": str(appr.id),
                    "mission_id": str(mission.id),
                    "mission_title": mission.title,
                    "run_id": str(run.id),
                    "workflow_id": run.workflow_id,
                    "gate_id": appr.gate_id,
                }
            )
        return out
    finally:
        s.close()


def get_approval_context(org_id: UUID, approval_id: UUID) -> dict | None:
    s = get_sessionmaker()()
    try:
        stmt = (
            select(ApprovalModel, MissionModel, MissionRunModel)
            .join(MissionRunModel, ApprovalModel.run_id == MissionRunModel.id)
            .join(MissionModel, MissionRunModel.mission_id == MissionModel.id)
            .where(MissionModel.org_id == org_id, ApprovalModel.id == approval_id)
        )
        row = s.execute(stmt).first()
        if row is None:
            return None
        appr, mission, run = row
        return {
            "approval_id": str(appr.id),
            "status": appr.status,
            "workflow_id": run.workflow_id,
            "mission_id": str(mission.id),
        }
    finally:
        s.close()
