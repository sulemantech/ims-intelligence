import datetime as dt

from app.schemas.base import ORMModel


class EmployeeOut(ORMModel):
    id: int
    first_name: str
    last_name: str
    email: str
    job_title: str | None
    department: str | None
    employment_type: str
    manager_id: int | None
    start_date: dt.date | None
    end_date: dt.date | None
    is_active: bool
