"""Dev auth routes. `dev-login` issues a token for the seeded dev user;
real OIDC replaces this in a later phase.
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select

from src.api.deps import PrincipalDep, SessionDep
from src.config import get_settings
from src.infrastructure.auth import Principal, mint_token
from src.infrastructure.persistence.models import UserModel

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginResponse(BaseModel):
    token: str
    user_id: str
    org_id: str
    email: str


@router.post("/dev-login", response_model=LoginResponse)
def dev_login(session: SessionDep) -> LoginResponse:
    email = get_settings().dev_user_email
    user = session.scalar(select(UserModel).where(UserModel.email == email))
    if user is None:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Dev user not seeded. Run the seed step.",
        )
    principal = Principal(user_id=user.id, org_id=user.org_id)
    return LoginResponse(
        token=mint_token(principal),
        user_id=str(user.id),
        org_id=str(user.org_id),
        email=user.email,
    )


@router.get("/me")
def me(principal: PrincipalDep) -> dict:
    return {"user_id": str(principal.user_id), "org_id": str(principal.org_id)}
