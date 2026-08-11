import datetime as dt

from sqlalchemy import Date, Enum, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.enums import AuditStandard, AuditStatus
from app.db.models.mixins import CompanyScopedMixin, IdMixin, TimestampMixin
from app.db.session import Base


class Audit(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "audits"

    audit_type: Mapped[str | None] = mapped_column(String(120))
    standard: Mapped[AuditStandard] = mapped_column(Enum(AuditStandard, name="audit_standard"), nullable=False)
    scheduled_date: Mapped[dt.date | None] = mapped_column(Date)
    completed_date: Mapped[dt.date | None] = mapped_column(Date)
    auditor: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[AuditStatus] = mapped_column(
        Enum(AuditStatus, name="audit_status"), default=AuditStatus.scheduled, nullable=False
    )
    findings_count: Mapped[int | None] = mapped_column(Integer)
    score: Mapped[Numeric | None] = mapped_column(Numeric(5, 2))
