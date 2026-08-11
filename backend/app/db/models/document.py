import datetime as dt

from sqlalchemy import BigInteger, Date, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.enums import DocumentStatus, DocumentType
from app.db.models.mixins import CompanyScopedMixin, IdMixin, TimestampMixin
from app.db.session import Base


class Document(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "documents"

    document_type: Mapped[DocumentType] = mapped_column(Enum(DocumentType, name="document_type"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    document_code: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    version: Mapped[str] = mapped_column(String(16), nullable=False)
    department: Mapped[str | None] = mapped_column(String(120))
    owner_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("employees.id"))
    effective_date: Mapped[dt.date | None] = mapped_column(Date)
    review_frequency_months: Mapped[int | None] = mapped_column(Integer)
    next_review_date: Mapped[dt.date | None] = mapped_column(Date)
    status: Mapped[DocumentStatus] = mapped_column(
        Enum(DocumentStatus, name="document_status"), default=DocumentStatus.current, nullable=False
    )
    planted_problem_code: Mapped[str | None] = mapped_column(String(64), index=True)
