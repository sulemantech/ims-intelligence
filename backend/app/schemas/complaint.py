import datetime as dt

from app.schemas.base import ORMModel


class ComplaintOut(ORMModel):
    id: int
    client_id: int
    project_id: int | None
    received_date: dt.date
    category: str | None
    description: str | None
    status: str
    resolution_date: dt.date | None


class ComplaintCreate(ORMModel):
    client_id: int
    project_id: int | None = None
    received_date: dt.date
    category: str | None = None
    description: str | None = None
