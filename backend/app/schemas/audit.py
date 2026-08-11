import datetime as dt
from decimal import Decimal

from app.schemas.base import ORMModel


class AuditOut(ORMModel):
    id: int
    audit_type: str | None
    standard: str
    scheduled_date: dt.date | None
    completed_date: dt.date | None
    auditor: str | None
    status: str
    findings_count: int | None
    score: Decimal | None
