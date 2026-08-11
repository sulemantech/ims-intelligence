from sqlalchemy import BigInteger, Boolean, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.enums import UserRole
from app.db.models.mixins import CompanyScopedMixin, IdMixin, TimestampMixin
from app.db.session import Base


class User(IdMixin, CompanyScopedMixin, TimestampMixin, Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole, name="user_role"), default=UserRole.viewer, nullable=False)
    employee_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("employees.id"))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
