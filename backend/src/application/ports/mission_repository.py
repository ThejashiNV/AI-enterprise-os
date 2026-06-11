"""Port: the application layer depends on this abstraction, not on a
concrete database. Implemented in infrastructure/persistence.
"""

from abc import ABC, abstractmethod
from uuid import UUID

from src.domain import Mission


class MissionRepository(ABC):
    @abstractmethod
    def add(self, mission: Mission) -> Mission: ...

    @abstractmethod
    def get(self, org_id: UUID, mission_id: UUID) -> Mission | None: ...

    @abstractmethod
    def list_for_org(self, org_id: UUID, limit: int = 100) -> list[Mission]: ...
