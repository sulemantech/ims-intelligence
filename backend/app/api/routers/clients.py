from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.client import Client
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.company import ClientOut

router = APIRouter(prefix="/api", tags=["clients"])


@router.get("/clients", response_model=list[ClientOut])
def list_clients(
    status: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Client]:
    stmt = select(Client).where(Client.company_id == user.company_id)
    if status is not None:
        stmt = stmt.where(Client.status == status)
    return list(db.scalars(stmt))
