import datetime as dt

from sqlalchemy import BigInteger, Date, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.enums import ActionPriority, ActionStatus, SourceType
from app.db.models.mixins import CompanyScopedMixin, IdMixin, TimestampMixin
from app.db.session import Base


class CorrectiveAction(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "corrective_actions"

    source_type: Mapped[SourceType] = mapped_column(Enum(SourceType, name="source_type"), nullable=False)
    source_id: Mapped[int | None] = mapped_column(BigInteger)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    assigned_to_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("employees.id"), index=True)
    priority: Mapped[ActionPriority] = mapped_column(
        Enum(ActionPriority, name="action_priority"), default=ActionPriority.medium, nullable=False
    )
    due_date: Mapped[dt.date | None] = mapped_column(Date)
    status: Mapped[ActionStatus] = mapped_column(
        Enum(ActionStatus, name="action_status"), default=ActionStatus.open, nullable=False
    )
    completed_date: Mapped[dt.date | None] = mapped_column(Date)
    planted_problem_code: Mapped[str | None] = mapped_column(String(64), index=True)
