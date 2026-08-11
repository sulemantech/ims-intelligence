from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.field_report import FieldReport
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.field_report import FieldReportOut

router = APIRouter(prefix="/api", tags=["field-reports"])


@router.get("/field-reports", response_model=list[FieldReportOut])
def list_field_reports(
    project_id: int | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[FieldReport]:
    stmt = select(FieldReport).where(FieldReport.company_id == user.company_id)
    if project_id is not None:
        stmt = stmt.where(FieldReport.project_id == project_id)
    if status is not None:
        stmt = stmt.where(FieldReport.status == status)
    return list(db.scalars(stmt))
