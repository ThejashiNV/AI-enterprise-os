"""Idempotent seed: ensures a default organization + dev user exist so
`/auth/dev-login` works locally. Run via `python -m src.infrastructure.persistence.seed`.
"""

from sqlalchemy import select

from src.config import get_settings
from src.domain import new_id

from .database import get_sessionmaker
from .models import OrgModel, UserModel

DEFAULT_ORG_NAME = "Acme Corp"


def seed() -> None:
    settings = get_settings()
    session = get_sessionmaker()()
    try:
        user = session.scalar(select(UserModel).where(UserModel.email == settings.dev_user_email))
        if user is not None:
            print(f"Seed: dev user already exists ({user.email})")
            return

        org = session.scalar(select(OrgModel).where(OrgModel.name == DEFAULT_ORG_NAME))
        if org is None:
            org = OrgModel(id=new_id(), name=DEFAULT_ORG_NAME)
            session.add(org)
            session.flush()

        user = UserModel(
            id=new_id(),
            org_id=org.id,
            email=settings.dev_user_email,
            name="Dev User",
        )
        session.add(user)
        session.commit()
        print(f"Seed: created org '{org.name}' and dev user '{user.email}'")
    finally:
        session.close()


if __name__ == "__main__":
    seed()
