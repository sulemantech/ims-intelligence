import datetime as dt

from sqlalchemy import ARRAY, BigInteger, Date, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.enums import TrainingStatus
from app.db.models.mixins import CompanyScopedMixin, IdMixin, TimestampMixin
from app.db.session import Base


class TrainingCourse(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "training_courses"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str | None] = mapped_column(String(120))
    required_for_roles: Mapped[list[str] | None] = mapped_column(ARRAY(String(120)))
    validity_period_months: Mapped[int | None] = mapped_column(Integer)


class TrainingRecord(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "training_records"

    employee_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("employees.id"), nullable=False, index=True)
    course_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("training_courses.id"), nullable=False, index=True)
    issued_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    expiry_date: Mapped[dt.date | None] = mapped_column(Date)
    certificate_number: Mapped[str | None] = mapped_column(String(120))
    provider: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[TrainingStatus] = mapped_column(
        Enum(TrainingStatus, name="training_status"), default=TrainingStatus.valid, nullable=False
    )
    planted_problem_code: Mapped[str | None] = mapped_column(String(64), index=True)
