import datetime as dt
import uuid

from sqlalchemy import BigInteger, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.enums import AgentAuditStatus
from app.db.models.mixins import CompanyScopedMixin, TimestampMixin
from app.db.session import Base


class AgentAuditRecord(CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "agent_audit_records"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)
    query_text: Mapped[str] = mapped_column(Text, nullable=False)
    intent: Mapped[str | None] = mapped_column(String(64))
    tools_used: Mapped[list | None] = mapped_column(JSONB)
    evidence_retrieved: Mapped[list | None] = mapped_column(JSONB)
    findings: Mapped[list | None] = mapped_column(JSONB)
    recommendations: Mapped[list | None] = mapped_column(JSONB)
    status: Mapped[AgentAuditStatus] = mapped_column(
        Enum(AgentAuditStatus, name="agent_audit_status"), default=AgentAuditStatus.pending_approval, nullable=False
    )
    approved_by_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"))
    approved_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True))
    actions_created: Mapped[list | None] = mapped_column(JSONB)
