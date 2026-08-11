import datetime as dt
import random

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.company import Company
from app.db.models.employee import Employee
from app.db.models.enums import TrainingStatus
from app.db.models.training import TrainingCourse, TrainingRecord

SITE_ROLES = ["Site Supervisor", "Site Foreman", "Leading Hand", "Plant Operator", "Labourer"]
OFFICE_ROLES = ["Managing Director", "Office Manager", "HR Coordinator", "Administrator", "Procurement Manager",
                "Procurement Officer", "Supplier Coordinator"]

# (name, category, required_for_roles, validity_period_months)
COURSE_PLAN: list[tuple[str, str, list[str], int | None]] = [
    ("White Card (Construction Induction)", "Safety", SITE_ROLES + ["Project Manager", "Project Engineer",
     "Design Engineer", "HSEQ Manager", "Safety Officer"], None),
    ("Working at Heights", "Safety", ["Site Supervisor", "Site Foreman", "Leading Hand", "Plant Operator",
     "Labourer"], 36),
    ("Confined Space Entry", "Safety", ["Site Supervisor", "Site Foreman"], 24),
    ("First Aid", "Safety", ["Site Supervisor", "HSEQ Manager", "Safety Officer", "Site Foreman"], 36),
    ("Manual Handling", "Safety", SITE_ROLES, 24),
    ("Traffic Control", "Safety", ["Labourer", "Plant Operator"], 36),
    ("Asbestos Awareness", "Environmental", ["Site Supervisor", "Site Foreman", "Labourer",
     "Environmental Advisor"], 24),
    ("ISO 9001 Internal Auditor", "Quality", ["Quality Manager", "Quality Officer", "HSEQ Manager"], 36),
    ("Excavation & Trenching Safety", "Safety", ["Site Supervisor", "Site Foreman", "Plant Operator"], 24),
    ("Forklift License (LF)", "Plant", ["Plant Operator"], 60),
    ("Fire Warden", "Safety", OFFICE_ROLES, 36),
    ("Environmental Awareness", "Environmental", SITE_ROLES + ["Environmental Advisor", "HSEQ Manager"], 24),
]

PROVIDERS = ["Site Safe Training Australia", "BuildSafe Institute", "National Skills Academy",
             "Southern Compliance College", "Apex WHS Training"]


def generate_training_courses(session: Session, rng: random.Random, fake: Faker, company: Company) -> list[TrainingCourse]:
    courses = []
    for name, category, roles, validity in COURSE_PLAN:
        course = TrainingCourse(
            company_id=company.id,
            name=name,
            category=category,
            required_for_roles=roles,
            validity_period_months=validity,
        )
        session.add(course)
        courses.append(course)
    session.flush()
    return courses


def generate_training_records(
    session: Session, rng: random.Random, fake: Faker, company: Company,
    employees: list[Employee], courses: list[TrainingCourse],
) -> list[TrainingRecord]:
    records = []
    for employee in employees:
        for course in courses:
            if employee.job_title not in (course.required_for_roles or []):
                continue

            today = dt.date.today()
            latest = today - dt.timedelta(days=14)  # must already be issued
            earliest = max(employee.start_date, today - dt.timedelta(days=365 * 3))
            if course.validity_period_months:
                # bound so expiry_date stays in the future for baseline (non-planted)
                # records — only the deliberately planted ones should read as expired
                validity_days = course.validity_period_months * 30
                earliest = max(earliest, today - dt.timedelta(days=validity_days - 14))
            issued_date = fake.date_between(start_date=min(earliest, latest), end_date=latest)
            expiry_date = None
            if course.validity_period_months:
                expiry_date = issued_date + dt.timedelta(days=course.validity_period_months * 30)

            record = TrainingRecord(
                company_id=company.id,
                employee_id=employee.id,
                course_id=course.id,
                issued_date=issued_date,
                expiry_date=expiry_date,
                certificate_number=f"CERT-{rng.randint(100000, 999999)}",
                provider=rng.choice(PROVIDERS),
                status=TrainingStatus.valid,
            )
            session.add(record)
            records.append(record)

    session.flush()
    return records
