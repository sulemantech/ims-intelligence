import datetime as dt

from sqlalchemy import BigInteger, Date, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.enums import AssetStatus
from app.db.models.mixins import CompanyScopedMixin, IdMixin, TimestampMixin
from app.db.session import Base


class Asset(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "assets"

    project_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("projects.id"), index=True)
    asset_tag: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str | None] = mapped_column(String(120))
    location: Mapped[str | None] = mapped_column(String(255))
    last_inspection_date: Mapped[dt.date | None] = mapped_column(Date)
    inspection_frequency_days: Mapped[int | None] = mapped_column(Integer)
    next_inspection_due: Mapped[dt.date | None] = mapped_column(Date)
    status: Mapped[AssetStatus] = mapped_column(
        Enum(AssetStatus, name="asset_status"), default=AssetStatus.in_service, nullable=False
    )
    responsible_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("employees.id"))
    planted_problem_code: Mapped[str | None] = mapped_column(String(64), index=True)
