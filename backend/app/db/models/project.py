import datetime as dt
from decimal import Decimal

from sqlalchemy import BigInteger, Date, Enum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.enums import ProjectStatus, ProjectType, RiskRating
from app.db.models.mixins import CompanyScopedMixin, IdMixin, TimestampMixin
from app.db.session import Base


class Project(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "projects"

    client_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("clients.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(32), nullable=False, unique=True)
    project_type: Mapped[ProjectType] = mapped_column(Enum(ProjectType, name="project_type"), nullable=False)
    status: Mapped[ProjectStatus] = mapped_column(
        Enum(ProjectStatus, name="project_status"), default=ProjectStatus.planned, nullable=False
    )
    site_address: Mapped[str | None] = mapped_column(String(500))
    start_date: Mapped[dt.date | None] = mapped_column(Date)
    planned_end_date: Mapped[dt.date | None] = mapped_column(Date)
    actual_end_date: Mapped[dt.date | None] = mapped_column(Date)
    project_manager_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("employees.id"))
    risk_rating: Mapped[RiskRating | None] = mapped_column(Enum(RiskRating, name="risk_rating"))
    contract_value: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))

    assignments: Mapped[list["ProjectAssignment"]] = relationship(back_populates="project")


class ProjectAssignment(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "project_assignments"

    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("projects.id"), nullable=False, index=True)
    employee_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("employees.id"), nullable=False, index=True)
    role_on_project: Mapped[str | None] = mapped_column(String(120))
    start_date: Mapped[dt.date | None] = mapped_column(Date)
    end_date: Mapped[dt.date | None] = mapped_column(Date)

    project: Mapped["Project"] = relationship(back_populates="assignments")
