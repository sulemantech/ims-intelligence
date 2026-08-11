from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.audit import Audit
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.audit import AuditOut

router = APIRouter(prefix="/api", tags=["audits"])


@router.get("/audits", response_model=list[AuditOut])
def list_audits(
    standard: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Audit]:
    stmt = select(Audit).where(Audit.company_id == user.company_id)
    if standard is not None:
        stmt = stmt.where(Audit.standard == standard)
    return list(db.scalars(stmt))
