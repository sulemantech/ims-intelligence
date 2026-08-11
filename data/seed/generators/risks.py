import datetime as dt
import random

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.company import Company
from app.db.models.employee import Employee
from app.db.models.enums import RiskRating, RiskStatus
from app.db.models.project import Project
from app.db.models.risk import Risk

RISK_TEMPLATES: list[tuple[str, str]] = [
    ("Fall from height on scaffolding", "Safety"),
    ("Trench collapse during excavation", "Safety"),
    ("Struck-by mobile plant on site", "Safety"),
    ("Manual handling injury", "Safety"),
    ("Electrical contact with overhead services", "Safety"),
    ("Exposure to airborne silica dust", "Safety"),
    ("Fire/explosion from hot works", "Safety"),
    ("Confined space asphyxiation", "Safety"),
    ("Uncontrolled stormwater discharge", "Environmental"),
    ("Contamination of adjacent waterway", "Environmental"),
    ("Excessive noise/vibration to neighbours", "Environmental"),
    ("Improper hazardous waste disposal", "Environmental"),
    ("Non-conforming concrete supply", "Quality"),
    ("Defective structural steel fabrication", "Quality"),
    ("Non-compliant fire-rated materials", "Quality"),
    ("Design documentation error", "Quality"),
    ("Subcontractor insolvency", "Commercial"),
    ("Material cost escalation", "Commercial"),
    ("Client scope creep without variation", "Commercial"),
    ("Key personnel turnover on project", "Commercial"),
    ("Weather-driven programme delay", "Schedule"),
    ("Long-lead item procurement delay", "Schedule"),
    ("Approvals/permit delay", "Schedule"),
    ("Site access restriction by council", "Schedule"),
    ("Cyber security breach of project data", "Security"),
]

REVIEW_FREQUENCY_DAYS = {
    RiskRating.critical: 60,
    RiskRating.high: 90,
    RiskRating.medium: 180,
    RiskRating.low: 365,
}

OWNER_TITLES = ["HSEQ Manager", "Safety Officer", "Environmental Advisor", "Quality Manager", "Project Manager"]


def generate_risks(
    session: Session, rng: random.Random, fake: Faker, company: Company,
    projects: list[Project], employees: list[Employee], count: int = 50,
) -> list[Risk]:
    owners = [e for e in employees if e.job_title in OWNER_TITLES]

    risks = []
    for _ in range(count):
        title, category = rng.choice(RISK_TEMPLATES)
        rating = rng.choices(
            [RiskRating.low, RiskRating.medium, RiskRating.high, RiskRating.critical],
            weights=[4, 5, 3, 1],
        )[0]
        likelihood = rng.randint(1, 5)
        consequence = rng.randint(1, 5)
        identified_date = fake.date_between(start_date="-2y", end_date="-30d")
        frequency = REVIEW_FREQUENCY_DAYS[rating]
        last_review_date = fake.date_between(
            start_date=max(identified_date, dt.date.today() - dt.timedelta(days=frequency)),
            end_date="today",
        )

        risk = Risk(
            company_id=company.id,
            project_id=rng.choice(projects).id if rng.random() < 0.85 else None,
            title=title,
            category=category,
            description=f"{title}. Identified during routine site risk assessment.",
            likelihood=likelihood,
            consequence=consequence,
            risk_rating=rating,
            owner_id=rng.choice(owners).id if owners else None,
            identified_date=identified_date,
            last_review_date=last_review_date,
            review_frequency_days=frequency,
            status=rng.choices([RiskStatus.open, RiskStatus.monitored, RiskStatus.closed], weights=[5, 4, 1])[0],
        )
        session.add(risk)
        risks.append(risk)

    session.flush()
    return risks
