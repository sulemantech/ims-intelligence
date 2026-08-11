import datetime as dt
import random

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.client import Client
from app.db.models.company import Company
from app.db.models.complaint import Complaint
from app.db.models.enums import ComplaintStatus
from app.db.models.project import Project
from app.domain.status_rules import COMPLAINT_SLA_DAYS

COMPLAINT_TEMPLATES = [
    ("Noise", "Client raised concerns about early morning noise from site works."),
    ("Programme", "Client queried delay against agreed programme milestones."),
    ("Quality", "Client identified defects in completed finishes requiring rectification."),
    ("Communication", "Client reported delayed response to site query."),
    ("Cleanliness", "Client raised concerns about site presentation and housekeeping."),
]


def generate_complaints(
    session: Session, rng: random.Random, fake: Faker, company: Company,
    clients: list[Client], projects: list[Project], count: int = 15,
) -> list[Complaint]:
    complaints = []
    for _ in range(count):
        category, description = rng.choice(COMPLAINT_TEMPLATES)
        status = rng.choices(
            [ComplaintStatus.resolved, ComplaintStatus.closed, ComplaintStatus.investigating, ComplaintStatus.open],
            weights=[5, 3, 1, 1],
        )[0]
        if status in (ComplaintStatus.resolved, ComplaintStatus.closed):
            received_date = fake.date_between(start_date="-1y", end_date="-14d")
            resolution_date = received_date + dt.timedelta(days=rng.randint(1, 12))
        else:
            # still-open baseline complaints must stay within SLA — only the
            # deliberately planted ones should read as unresolved-overdue
            received_date = fake.date_between(
                start_date=dt.date.today() - dt.timedelta(days=COMPLAINT_SLA_DAYS - 2), end_date="today"
            )
            resolution_date = None

        project = rng.choice(projects)
        complaint = Complaint(
            company_id=company.id,
            client_id=project.client_id,
            project_id=project.id,
            received_date=received_date,
            category=category,
            description=description,
            status=status,
            resolution_date=resolution_date,
        )
        session.add(complaint)
        complaints.append(complaint)

    session.flush()
    return complaints
