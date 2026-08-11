import datetime as dt

from sqlalchemy import BigInteger, Date, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.enums import IncidentCategory, IncidentSeverity, IncidentStatus
from app.db.models.mixins import CompanyScopedMixin, IdMixin, TimestampMixin
from app.db.session import Base


class Incident(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "incidents"

    project_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("projects.id"), index=True)
    reported_by_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("employees.id"))
    incident_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    category: Mapped[IncidentCategory] = mapped_column(Enum(IncidentCategory, name="incident_category"), nullable=False)
    severity: Mapped[IncidentSeverity] = mapped_column(Enum(IncidentSeverity, name="incident_severity"), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    location: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[IncidentStatus] = mapped_column(
        Enum(IncidentStatus, name="incident_status"), default=IncidentStatus.reported, nullable=False
    )
    root_cause: Mapped[str | None] = mapped_column(Text)
    recurrence_group_id: Mapped[str | None] = mapped_column(String(64), index=True)
    planted_problem_code: Mapped[str | None] = mapped_column(String(64), index=True)
