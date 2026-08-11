from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.company import Company
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.company import CompanyOut

router = APIRouter(prefix="/api", tags=["company"])


@router.get("/company", response_model=CompanyOut)
def get_company(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> Company:
    company = db.get(Company, user.company_id)
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
    return company
