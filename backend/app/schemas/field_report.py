import datetime as dt

from app.schemas.base import ORMModel


class FieldReportOut(ORMModel):
    id: int
    project_id: int
    submitted_by_id: int | None
    report_date: dt.date
    report_type: str
    content: str | None
    status: str
    missing_fields: list[str] | None
    photos_attached: bool
