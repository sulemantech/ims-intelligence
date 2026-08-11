import random

from faker import Faker
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.models.company import Company
from app.db.models.employee import Employee
from app.db.models.enums import UserRole
from app.db.models.user import User

# email -> (password, role, job_title to link)
DEMO_ACCOUNTS: list[tuple[str, str, UserRole, str]] = [
    ("admin@southernbuild.com.au", "AdminPass123!", UserRole.admin, "Managing Director"),
    ("manager@southernbuild.com.au", "ManagerPass123!", UserRole.manager, "HSEQ Manager"),
    ("viewer@southernbuild.com.au", "ViewerPass123!", UserRole.viewer, "Quality Officer"),
]


def generate_users(
    session: Session, rng: random.Random, fake: Faker, company: Company, employees: list[Employee],
) -> list[User]:
    by_title: dict[str, list[Employee]] = {}
    for emp in employees:
        by_title.setdefault(emp.job_title, []).append(emp)

    users = []
    for email, password, role, job_title in DEMO_ACCOUNTS:
        linked_employee = by_title.get(job_title, [None])[0]
        user = User(
            company_id=company.id,
            email=email,
            password_hash=hash_password(password),
            role=role,
            employee_id=linked_employee.id if linked_employee else None,
            is_active=True,
        )
        session.add(user)
        users.append(user)

    session.flush()
    return users
