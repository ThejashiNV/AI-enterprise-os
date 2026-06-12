"""Mission CRUD routes. Thin handlers: parse, call the service, map to DTO.
All operations are tenant-scoped via the authenticated principal.
"""

from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from src.api.deps import MissionServiceDep, PrincipalDep, WorkflowEngineDep
from src.api.schemas.mission import MissionCreate, MissionOut
from src.domain import MissionStatus, new_id
from src.infrastructure.persistence import execution_store as store

router = APIRouter(prefix="/missions", tags=["missions"])


class RunOut(BaseModel):
    run_id: str
    workflow_id: str
    status: str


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


def _require_mission(service: MissionServiceDep, principal: PrincipalDep, mission_id: UUID):
    mission = service.get(principal.org_id, mission_id)
    if mission is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Mission not found")
    return mission


@router.post("/{mission_id}/run", response_model=RunOut, status_code=status.HTTP_202_ACCEPTED)
async def run_mission(
    mission_id: UUID,
    principal: PrincipalDep,
    service: MissionServiceDep,
    engine: WorkflowEngineDep,
) -> RunOut:
    mission = _require_mission(service, principal, mission_id)
    if mission.status is not MissionStatus.DRAFT:
        raise HTTPException(status.HTTP_409_CONFLICT, f"Mission is {mission.status.value}")

    run_id = new_id()
    workflow_id = f"mission-{run_id}"
    store.create_run(run_id, mission_id, workflow_id)
    store.set_mission_status(mission_id, MissionStatus.PLANNING.value)
    await engine.start_mission(
        run_id=str(run_id),
        mission_id=str(mission_id),
        prompt=mission.prompt,
        require_approval=True,
    )
    return RunOut(run_id=str(run_id), workflow_id=workflow_id, status="PLANNING")


@router.get("/{mission_id}/runs")
def list_runs(
    mission_id: UUID, principal: PrincipalDep, service: MissionServiceDep
) -> list[dict]:
    _require_mission(service, principal, mission_id)
    return store.list_runs(mission_id)


@router.get("/{mission_id}/runs/{run_id}/state")
async def run_state(
    mission_id: UUID,
    run_id: UUID,
    principal: PrincipalDep,
    service: MissionServiceDep,
    engine: WorkflowEngineDep,
) -> dict:
    _require_mission(service, principal, mission_id)
    state = await engine.get_state(f"mission-{run_id}")
    if state:
        return state
    # Fallback: workflow closed/aged out — read terminal status from DB.
    result = store.get_run_result(run_id)
    return {"status": result["status"] if result else "UNKNOWN", "nodes": []}


@router.get("/{mission_id}/runs/{run_id}/events")
def run_events(
    mission_id: UUID, run_id: UUID, principal: PrincipalDep, service: MissionServiceDep
) -> list[dict]:
    _require_mission(service, principal, mission_id)
    return store.list_events(run_id)


@router.get("/{mission_id}/runs/{run_id}/result")
def run_result(
    mission_id: UUID, run_id: UUID, principal: PrincipalDep, service: MissionServiceDep
) -> dict:
    _require_mission(service, principal, mission_id)
    result = store.get_run_result(run_id)
    if result is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Run not found")
    return result
