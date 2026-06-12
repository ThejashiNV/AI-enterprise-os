"""SQLAlchemy ORM models — the data-plane representation.

Kept separate from domain entities; repositories map between the two so
the domain never depends on the ORM.
"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from .database import Base


class OrgModel(Base):
    __tablename__ = "organizations"

    id: Mapped[Uuid] = mapped_column(Uuid, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[Uuid] = mapped_column(Uuid, primary_key=True)
    org_id: Mapped[Uuid] = mapped_column(
        Uuid, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    email: Mapped[str] = mapped_column(String(320), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    org: Mapped[OrgModel] = relationship()


class MissionModel(Base):
    __tablename__ = "missions"

    id: Mapped[Uuid] = mapped_column(Uuid, primary_key=True)
    org_id: Mapped[Uuid] = mapped_column(
        Uuid, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    prompt: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="DRAFT")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class MissionRunModel(Base):
    __tablename__ = "mission_runs"

    id: Mapped[Uuid] = mapped_column(Uuid, primary_key=True)
    mission_id: Mapped[Uuid] = mapped_column(
        Uuid, ForeignKey("missions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    workflow_id: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="RUNNING")
    result_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AgentStepModel(Base):
    __tablename__ = "agent_steps"

    id: Mapped[Uuid] = mapped_column(Uuid, primary_key=True)
    run_id: Mapped[Uuid] = mapped_column(
        Uuid, ForeignKey("mission_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    agent_type: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="DONE")
    output_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    seq: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class ApprovalModel(Base):
    __tablename__ = "approvals"

    id: Mapped[Uuid] = mapped_column(Uuid, primary_key=True)
    run_id: Mapped[Uuid] = mapped_column(
        Uuid, ForeignKey("mission_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    gate_id: Mapped[str] = mapped_column(String(64), nullable=False, default="publish")
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="PENDING")
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class MissionEventModel(Base):
    __tablename__ = "mission_events"

    id: Mapped[Uuid] = mapped_column(Uuid, primary_key=True)
    run_id: Mapped[Uuid] = mapped_column(
        Uuid, ForeignKey("mission_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    event_type: Mapped[str] = mapped_column(String(64), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
