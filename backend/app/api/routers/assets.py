import datetime as dt

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.asset import Asset
from app.db.models.user import User
from app.db.session import get_db
from app.domain.status_rules import is_asset_inspection_overdue
from app.schemas.asset import AssetOut

router = APIRouter(prefix="/api", tags=["assets"])


@router.get("/assets", response_model=list[AssetOut])
def list_assets(
    project_id: int | None = None,
    inspection_overdue_only: bool = False,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Asset]:
    stmt = select(Asset).where(Asset.company_id == user.company_id)
    if project_id is not None:
        stmt = stmt.where(Asset.project_id == project_id)

    assets = list(db.scalars(stmt))
    if inspection_overdue_only:
        today = dt.date.today()
        assets = [a for a in assets if is_asset_inspection_overdue(a.next_inspection_due, today)]
    return assets
