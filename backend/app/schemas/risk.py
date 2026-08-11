import datetime as dt

from app.schemas.base import ORMModel


class RiskOut(ORMModel):
    id: int
    project_id: int | None
    title: str
    category: str | None
    description: str | None
    likelihood: int | None
    consequence: int | None
    risk_rating: str
    owner_id: int | None
    identified_date: dt.date | None
    last_review_date: dt.date | None
    review_frequency_days: int | None
    status: str


class RiskUpdate(ORMModel):
    title: str | None = None
    description: str | None = None
    likelihood: int | None = None
    consequence: int | None = None
    risk_rating: str | None = None
    last_review_date: dt.date | None = None
    review_frequency_days: int | None = None
    status: str | None = None
