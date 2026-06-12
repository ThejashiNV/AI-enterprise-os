"""FastAPI dependencies: DB session, current principal (tenant context),
and wired application services.
"""

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from src.application.ports import WorkflowEngine
from src.application.services import MissionService
from src.infrastructure.auth import Principal, verify_token
from src.infrastructure.persistence.database import get_session
from src.infrastructure.persistence.mission_repository import SqlMissionRepository
from src.infrastructure.temporal.engine import TemporalWorkflowEngine

SessionDep = Annotated[Session, Depends(get_session)]


def current_principal(
    authorization: Annotated[str | None, Header()] = None,
) -> Principal:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token")
    principal = verify_token(authorization.split(" ", 1)[1].strip())
    if principal is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token")
    return principal


PrincipalDep = Annotated[Principal, Depends(current_principal)]


def mission_service(session: SessionDep) -> MissionService:
    return MissionService(SqlMissionRepository(session))


MissionServiceDep = Annotated[MissionService, Depends(mission_service)]


def workflow_engine() -> WorkflowEngine:
    return TemporalWorkflowEngine()


WorkflowEngineDep = Annotated[WorkflowEngine, Depends(workflow_engine)]
