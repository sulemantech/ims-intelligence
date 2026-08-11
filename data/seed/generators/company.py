import datetime as dt
import random

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.company import Company

COMPANY_NAME = "SouthernBuild Pty Ltd"


def generate_company(session: Session, rng: random.Random, fake: Faker) -> Company:
    company = Company(
        name=COMPANY_NAME,
        abn="51 824 753 556",
        industry="Construction & Maintenance",
        employee_count=45,
        founded_date=dt.date(2008, 3, 1),
    )
    session.add(company)
    session.flush()
    return company
