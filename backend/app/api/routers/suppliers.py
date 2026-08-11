from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.supplier import Supplier
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.supplier import SupplierOut

router = APIRouter(prefix="/api", tags=["suppliers"])


@router.get("/suppliers", response_model=list[SupplierOut])
def list_suppliers(
    min_rating: float | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Supplier]:
    stmt = select(Supplier).where(Supplier.company_id == user.company_id)
    suppliers = list(db.scalars(stmt))
    if min_rating is not None:
        suppliers = [s for s in suppliers if s.performance_rating is not None and s.performance_rating >= min_rating]
    return suppliers
