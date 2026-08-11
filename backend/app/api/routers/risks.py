import datetime as dt

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.models.enums import UserRole
from app.db.models.risk import Risk
from app.db.models.user import User
from app.db.session import get_db
from app.domain.status_rules import is_risk_review_due
from app.schemas.risk import RiskOut, RiskUpdate

router = APIRouter(prefix="/api", tags=["risks"])


@router.get("/risks", response_model=list[RiskOut])
def list_risks(
    project_id: int | None = None,
    status: str | None = None,
    min_rating: str | None = None,
    review_due_only: bool = False,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Risk]:
    stmt = select(Risk).where(Risk.company_id == user.company_id)
    if project_id is not None:
        stmt = stmt.where(Risk.project_id == project_id)
    if status is not None:
        stmt = stmt.where(Risk.status == status)
    if min_rating is not None:
        ordered = ["low", "medium", "high", "critical"]
        allowed = ordered[ordered.index(min_rating):]
        stmt = stmt.where(Risk.risk_rating.in_(allowed))

    risks = list(db.scalars(stmt))
    if review_due_only:
        today = dt.date.today()
        risks = [
            r for r in risks
            if is_risk_review_due(r.risk_rating.value, r.last_review_date, r.review_frequency_days, today)
        ]
    return risks


@router.patch("/risks/{risk_id}", response_model=RiskOut)
def update_risk(
    risk_id: int,
    payload: RiskUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role(UserRole.manager, UserRole.admin)),
) -> Risk:
    risk = db.get(Risk, risk_id)
    if risk is None or risk.company_id != user.company_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Risk not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(risk, field, value)
    db.commit()
    db.refresh(risk)
    return risk
