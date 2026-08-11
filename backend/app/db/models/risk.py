import datetime as dt

from sqlalchemy import BigInteger, Date, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.enums import RiskRating, RiskStatus
from app.db.models.mixins import CompanyScopedMixin, IdMixin, TimestampMixin
from app.db.session import Base


class Risk(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "risks"

    project_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("projects.id"), index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str | None] = mapped_column(String(120))
    description: Mapped[str | None] = mapped_column(Text)
    likelihood: Mapped[int | None] = mapped_column(Integer)
    consequence: Mapped[int | None] = mapped_column(Integer)
    risk_rating: Mapped[RiskRating] = mapped_column(Enum(RiskRating, name="risk_rating"), nullable=False)
    owner_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("employees.id"))
    identified_date: Mapped[dt.date | None] = mapped_column(Date)
    last_review_date: Mapped[dt.date | None] = mapped_column(Date)
    review_frequency_days: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[RiskStatus] = mapped_column(
        Enum(RiskStatus, name="risk_status"), default=RiskStatus.open, nullable=False
    )
    planted_problem_code: Mapped[str | None] = mapped_column(String(64), index=True)
