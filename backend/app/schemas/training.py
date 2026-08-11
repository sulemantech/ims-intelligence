import datetime as dt

from app.schemas.base import ORMModel


class TrainingRecordOut(ORMModel):
    id: int
    employee_id: int
    course_id: int
    issued_date: dt.date
    expiry_date: dt.date | None
    certificate_number: str | None
    provider: str | None
    status: str
