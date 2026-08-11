import datetime as dt

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.models.enums import UserRole
from app.db.models.incident import Incident
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.incident import IncidentCreate, IncidentOut

router = APIRouter(prefix="/api", tags=["incidents"])


@router.get("/incidents", response_model=list[IncidentOut])
def list_incidents(
    project_id: int | None = None,
    since: dt.date | None = None,
    category: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Incident]:
    stmt = select(Incident).where(Incident.company_id == user.company_id)
    if project_id is not None:
        stmt = stmt.where(Incident.project_id == project_id)
    if since is not None:
        stmt = stmt.where(Incident.incident_date >= since)
    if category is not None:
        stmt = stmt.where(Incident.category == category)
    return list(db.scalars(stmt))


@router.post("/incidents", response_model=IncidentOut, status_code=201)
def create_incident(
    payload: IncidentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role(UserRole.manager, UserRole.admin)),
) -> Incident:
    incident = Incident(company_id=user.company_id, **payload.model_dump())
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return incident
