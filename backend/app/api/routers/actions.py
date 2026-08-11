import datetime as dt

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.models.action import CorrectiveAction
from app.db.models.enums import UserRole
from app.db.models.user import User
from app.db.session import get_db
from app.domain.status_rules import is_action_overdue
from app.schemas.action import CorrectiveActionCreate, CorrectiveActionOut, CorrectiveActionUpdate

router = APIRouter(prefix="/api", tags=["actions"])


@router.get("/actions", response_model=list[CorrectiveActionOut])
def list_actions(
    status: str | None = None,
    overdue_only: bool = False,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[CorrectiveAction]:
    stmt = select(CorrectiveAction).where(CorrectiveAction.company_id == user.company_id)
    if status is not None:
        stmt = stmt.where(CorrectiveAction.status == status)

    actions = list(db.scalars(stmt))
    if overdue_only:
        today = dt.date.today()
        actions = [a for a in actions if is_action_overdue(a.due_date, a.completed_date, today)]
    return actions


@router.post("/actions", response_model=CorrectiveActionOut, status_code=201)
def create_action(
    payload: CorrectiveActionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role(UserRole.manager, UserRole.admin)),
) -> CorrectiveAction:
    action = CorrectiveAction(company_id=user.company_id, **payload.model_dump())
    db.add(action)
    db.commit()
    db.refresh(action)
    return action


@router.patch("/actions/{action_id}", response_model=CorrectiveActionOut)
def update_action(
    action_id: int,
    payload: CorrectiveActionUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role(UserRole.manager, UserRole.admin)),
) -> CorrectiveAction:
    action = db.get(CorrectiveAction, action_id)
    if action is None or action.company_id != user.company_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Action not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(action, field, value)
    db.commit()
    db.refresh(action)
    return action
