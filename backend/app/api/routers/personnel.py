from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.employee import Employee
from app.db.models.project import ProjectAssignment
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.employee import EmployeeOut

router = APIRouter(prefix="/api", tags=["personnel"])


@router.get("/personnel", response_model=list[EmployeeOut])
def list_personnel(
    project_id: int | None = None,
    department: str | None = None,
    is_active: bool = True,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Employee]:
    stmt = select(Employee).where(Employee.company_id == user.company_id, Employee.is_active == is_active)
    if department is not None:
        stmt = stmt.where(Employee.department == department)
    if project_id is not None:
        employee_ids = select(ProjectAssignment.employee_id).where(ProjectAssignment.project_id == project_id)
        stmt = stmt.where(Employee.id.in_(employee_ids))
    return list(db.scalars(stmt))
