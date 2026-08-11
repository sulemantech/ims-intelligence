import datetime as dt

from sqlalchemy import BigInteger, Date, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.enums import ComplaintStatus
from app.db.models.mixins import CompanyScopedMixin, IdMixin, TimestampMixin
from app.db.session import Base


class Complaint(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "complaints"

    client_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("clients.id"), nullable=False, index=True)
    project_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("projects.id"))
    received_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    category: Mapped[str | None] = mapped_column(String(120))
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[ComplaintStatus] = mapped_column(
        Enum(ComplaintStatus, name="complaint_status"), default=ComplaintStatus.open, nullable=False
    )
    resolution_date: Mapped[dt.date | None] = mapped_column(Date)
    planted_problem_code: Mapped[str | None] = mapped_column(String(64), index=True)
