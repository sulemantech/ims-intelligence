import datetime as dt

from sqlalchemy import ARRAY, BigInteger, Boolean, Date, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.enums import FieldReportStatus, FieldReportType
from app.db.models.mixins import CompanyScopedMixin, IdMixin, TimestampMixin
from app.db.session import Base


class FieldReport(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "field_reports"

    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("projects.id"), nullable=False, index=True)
    submitted_by_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("employees.id"))
    report_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    report_type: Mapped[FieldReportType] = mapped_column(Enum(FieldReportType, name="field_report_type"), nullable=False)
    content: Mapped[str | None] = mapped_column(Text)
    status: Mapped[FieldReportStatus] = mapped_column(
        Enum(FieldReportStatus, name="field_report_status"), default=FieldReportStatus.complete, nullable=False
    )
    missing_fields: Mapped[list[str] | None] = mapped_column(ARRAY(String(120)))
    photos_attached: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    planted_problem_code: Mapped[str | None] = mapped_column(String(64), index=True)
