import datetime as dt

from sqlalchemy import BigInteger, Date, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.enums import SupplierStatus
from app.db.models.mixins import CompanyScopedMixin, IdMixin, TimestampMixin
from app.db.session import Base


class Supplier(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "suppliers"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str | None] = mapped_column(String(120))
    abn: Mapped[str | None] = mapped_column(String(32))
    contract_start: Mapped[dt.date | None] = mapped_column(Date)
    contract_end: Mapped[dt.date | None] = mapped_column(Date)
    performance_rating: Mapped[Numeric | None] = mapped_column(Numeric(3, 2))
    last_evaluation_date: Mapped[dt.date | None] = mapped_column(Date)
    status: Mapped[SupplierStatus] = mapped_column(
        Enum(SupplierStatus, name="supplier_status"), default=SupplierStatus.active, nullable=False
    )
    planted_problem_code: Mapped[str | None] = mapped_column(String(64), index=True)


class SupplierEvaluation(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "supplier_evaluations"

    supplier_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("suppliers.id"), nullable=False, index=True)
    evaluation_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    score: Mapped[Numeric] = mapped_column(Numeric(3, 2), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    evaluator_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("employees.id"))
