"""Mission use-cases. Orchestrates the domain + repository port; contains
no HTTP or SQL specifics.
"""

from uuid import UUID

from src.application.ports import MissionRepository
from src.domain import Mission


class MissionService:
    def __init__(self, repo: MissionRepository) -> None:
        self._repo = repo

    def create(self, org_id: UUID, title: str, prompt: str) -> Mission:
        mission = Mission.create(org_id=org_id, title=title, prompt=prompt)
        return self._repo.add(mission)

    def get(self, org_id: UUID, mission_id: UUID) -> Mission | None:
        return self._repo.get(org_id, mission_id)

    def list(self, org_id: UUID, limit: int = 100) -> list[Mission]:
        return self._repo.list_for_org(org_id, limit=limit)
