from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.complaint import Complaint
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.complaint import ComplaintOut

router = APIRouter(prefix="/api", tags=["complaints"])


@router.get("/complaints", response_model=list[ComplaintOut])
def list_complaints(
    status: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Complaint]:
    stmt = select(Complaint).where(Complaint.company_id == user.company_id)
    if status is not None:
        stmt = stmt.where(Complaint.status == status)
    return list(db.scalars(stmt))
