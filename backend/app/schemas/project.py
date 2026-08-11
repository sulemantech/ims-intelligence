import datetime as dt
from decimal import Decimal

from app.schemas.base import ORMModel


class ProjectAssignmentOut(ORMModel):
    id: int
    project_id: int
    employee_id: int
    role_on_project: str | None
    start_date: dt.date | None
    end_date: dt.date | None


class ProjectOut(ORMModel):
    id: int
    client_id: int
    name: str
    code: str
    project_type: str
    status: str
    site_address: str | None
    start_date: dt.date | None
    planned_end_date: dt.date | None
    actual_end_date: dt.date | None
    project_manager_id: int | None
    risk_rating: str | None
    contract_value: Decimal | None
