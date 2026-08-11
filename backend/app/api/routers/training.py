from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.training import TrainingRecord
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.training import TrainingRecordOut

router = APIRouter(prefix="/api", tags=["training"])


@router.get("/training", response_model=list[TrainingRecordOut])
def list_training_records(
    employee_id: int | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[TrainingRecord]:
    stmt = select(TrainingRecord).where(TrainingRecord.company_id == user.company_id)
    if employee_id is not None:
        stmt = stmt.where(TrainingRecord.employee_id == employee_id)
    if status is not None:
        stmt = stmt.where(TrainingRecord.status == status)
    return list(db.scalars(stmt))
