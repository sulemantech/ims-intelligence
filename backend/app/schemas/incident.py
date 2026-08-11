import datetime as dt

from app.schemas.base import ORMModel


class IncidentOut(ORMModel):
    id: int
    project_id: int | None
    reported_by_id: int | None
    incident_date: dt.date
    category: str
    severity: str
    description: str | None
    location: str | None
    status: str
    root_cause: str | None
    recurrence_group_id: str | None


class IncidentCreate(ORMModel):
    project_id: int | None = None
    reported_by_id: int | None = None
    incident_date: dt.date
    category: str
    severity: str
    description: str | None = None
    location: str | None = None
