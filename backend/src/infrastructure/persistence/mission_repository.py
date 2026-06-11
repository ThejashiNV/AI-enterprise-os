"""SQLAlchemy implementation of the MissionRepository port.

Maps between the MissionModel (ORM) and the Mission domain entity so the
domain stays persistence-ignorant.
"""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.application.ports import MissionRepository
from src.domain import Mission, MissionStatus

from .models import MissionModel


def _to_domain(row: MissionModel) -> Mission:
    return Mission(
        id=row.id,
        org_id=row.org_id,
        title=row.title,
        prompt=row.prompt,
        status=MissionStatus(row.status),
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


class SqlMissionRepository(MissionRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, mission: Mission) -> Mission:
        row = MissionModel(
            id=mission.id,
            org_id=mission.org_id,
            title=mission.title,
            prompt=mission.prompt,
            status=mission.status.value,
        )
        self._session.add(row)
        self._session.commit()
        self._session.refresh(row)
        return _to_domain(row)

    def get(self, org_id: UUID, mission_id: UUID) -> Mission | None:
        row = self._session.get(MissionModel, mission_id)
        if row is None or row.org_id != org_id:
            return None
        return _to_domain(row)

    def list_for_org(self, org_id: UUID, limit: int = 100) -> list[Mission]:
        stmt = (
            select(MissionModel)
            .where(MissionModel.org_id == org_id)
            .order_by(MissionModel.created_at.desc())
            .limit(limit)
        )
        return [_to_domain(r) for r in self._session.scalars(stmt)]
