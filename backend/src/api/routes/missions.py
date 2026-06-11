"""Mission CRUD routes. Thin handlers: parse, call the service, map to DTO.
All operations are tenant-scoped via the authenticated principal.
"""

from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from src.api.deps import MissionServiceDep, PrincipalDep
from src.api.schemas.mission import MissionCreate, MissionOut

router = APIRouter(prefix="/missions", tags=["missions"])


@router.post("", response_model=MissionOut, status_code=status.HTTP_201_CREATED)
def create_mission(
    body: MissionCreate,
    principal: PrincipalDep,
    service: MissionServiceDep,
) -> MissionOut:
    mission = service.create(principal.org_id, body.title, body.prompt)
    return MissionOut.from_domain(mission)


@router.get("", response_model=list[MissionOut])
def list_missions(principal: PrincipalDep, service: MissionServiceDep) -> list[MissionOut]:
    return [MissionOut.from_domain(m) for m in service.list(principal.org_id)]


@router.get("/{mission_id}", response_model=MissionOut)
def get_mission(
    mission_id: UUID,
    principal: PrincipalDep,
    service: MissionServiceDep,
) -> MissionOut:
    mission = service.get(principal.org_id, mission_id)
    if mission is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Mission not found")
    return MissionOut.from_domain(mission)
