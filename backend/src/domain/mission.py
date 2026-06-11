"""Mission aggregate — the heart of the domain.

Framework-free: no SQLAlchemy, FastAPI, or Temporal imports here. The
state machine and its invariants live in this module and are enforced
regardless of how a mission is persisted or executed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID

from .ids import new_id


class MissionStatus(str, Enum):
    DRAFT = "DRAFT"
    PLANNING = "PLANNING"
    RUNNING = "RUNNING"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    REVIEWING = "REVIEWING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


# Allowed forward transitions. Enforced by `Mission.transition_to`.
_ALLOWED: dict[MissionStatus, set[MissionStatus]] = {
    MissionStatus.DRAFT: {MissionStatus.PLANNING, MissionStatus.CANCELLED},
    MissionStatus.PLANNING: {MissionStatus.RUNNING, MissionStatus.FAILED, MissionStatus.CANCELLED},
    MissionStatus.RUNNING: {
        MissionStatus.AWAITING_APPROVAL,
        MissionStatus.REVIEWING,
        MissionStatus.COMPLETED,
        MissionStatus.FAILED,
        MissionStatus.CANCELLED,
    },
    MissionStatus.AWAITING_APPROVAL: {
        MissionStatus.RUNNING,
        MissionStatus.REVIEWING,
        MissionStatus.COMPLETED,
        MissionStatus.FAILED,
        MissionStatus.CANCELLED,
    },
    MissionStatus.REVIEWING: {
        MissionStatus.COMPLETED,
        MissionStatus.FAILED,
        MissionStatus.CANCELLED,
    },
    MissionStatus.COMPLETED: set(),
    MissionStatus.FAILED: set(),
    MissionStatus.CANCELLED: set(),
}

TERMINAL_STATES = {MissionStatus.COMPLETED, MissionStatus.FAILED, MissionStatus.CANCELLED}


class InvalidTransition(Exception):
    """Raised when a mission is moved between states illegally."""


def _now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class Mission:
    org_id: UUID
    title: str
    prompt: str
    id: UUID = field(default_factory=new_id)
    status: MissionStatus = MissionStatus.DRAFT
    created_at: datetime = field(default_factory=_now)
    updated_at: datetime = field(default_factory=_now)

    @classmethod
    def create(cls, org_id: UUID, title: str, prompt: str) -> "Mission":
        title = (title or "").strip()
        prompt = (prompt or "").strip()
        if not title:
            raise ValueError("Mission title must not be empty")
        if not prompt:
            raise ValueError("Mission prompt must not be empty")
        return cls(org_id=org_id, title=title, prompt=prompt)

    def transition_to(self, target: MissionStatus) -> None:
        if target not in _ALLOWED[self.status]:
            raise InvalidTransition(f"{self.status.value} -> {target.value} is not allowed")
        self.status = target
        self.updated_at = _now()

    @property
    def is_terminal(self) -> bool:
        return self.status in TERMINAL_STATES
