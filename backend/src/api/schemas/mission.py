"""Wire DTOs for missions. Separate from domain entities so API evolution
does not fracture the domain model.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from src.domain import Mission


class MissionCreate(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    prompt: str = Field(min_length=1)


class MissionOut(BaseModel):
    id: UUID
    org_id: UUID
    title: str
    prompt: str
    status: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_domain(cls, m: Mission) -> "MissionOut":
        return cls(
            id=m.id,
            org_id=m.org_id,
            title=m.title,
            prompt=m.prompt,
            status=m.status.value,
            created_at=m.created_at,
            updated_at=m.updated_at,
        )
