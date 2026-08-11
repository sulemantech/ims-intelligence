import datetime as dt
import random
from decimal import Decimal

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.audit import Audit
from app.db.models.company import Company
from app.db.models.enums import AuditStandard, AuditStatus

AUDITORS = ["Internal Audit Team", "TÜV Compliance Partners", "Meridian Certification Services"]


def generate_audits(session: Session, rng: random.Random, fake: Faker, company: Company, count: int = 15) -> list[Audit]:
    audits = []
    for _ in range(count):
        standard = rng.choice(list(AuditStandard))
        status = rng.choices([AuditStatus.completed, AuditStatus.scheduled], weights=[7, 3])[0]
        scheduled_date = fake.date_between(start_date="-2y", end_date="+6M")
        completed_date = None
        findings_count = None
        score = None
        if status == AuditStatus.completed:
            completed_date = scheduled_date + dt.timedelta(days=rng.randint(0, 5))
            findings_count = rng.randint(0, 6)
            score = Decimal(str(round(rng.uniform(70, 98), 1)))

        audit = Audit(
            company_id=company.id,
            audit_type=rng.choice(["Internal Audit", "Surveillance Audit", "Certification Audit"]),
            standard=standard,
            scheduled_date=scheduled_date,
            completed_date=completed_date,
            auditor=rng.choice(AUDITORS),
            status=status,
            findings_count=findings_count,
            score=score,
        )
        session.add(audit)
        audits.append(audit)

    session.flush()
    return audits
