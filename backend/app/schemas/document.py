import datetime as dt

from app.schemas.base import ORMModel


class DocumentOut(ORMModel):
    id: int
    document_type: str
    title: str
    document_code: str
    version: str
    department: str | None
    owner_id: int | None
    effective_date: dt.date | None
    review_frequency_months: int | None
    next_review_date: dt.date | None
    status: str
