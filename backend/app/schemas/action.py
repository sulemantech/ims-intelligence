import datetime as dt

from app.schemas.base import ORMModel


class CorrectiveActionOut(ORMModel):
    id: int
    source_type: str
    source_id: int | None
    title: str
    description: str | None
    assigned_to_id: int | None
    priority: str
    due_date: dt.date | None
    status: str
    completed_date: dt.date | None


class CorrectiveActionCreate(ORMModel):
    title: str
    description: str | None = None
    assigned_to_id: int | None = None
    priority: str = "medium"
    due_date: dt.date | None = None
    source_type: str
    source_id: int | None = None


class CorrectiveActionUpdate(ORMModel):
    title: str | None = None
    description: str | None = None
    assigned_to_id: int | None = None
    priority: str | None = None
    due_date: dt.date | None = None
    status: str | None = None
    completed_date: dt.date | None = None
