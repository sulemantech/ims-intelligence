import datetime as dt
import random

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.asset import Asset
from app.db.models.company import Company
from app.db.models.employee import Employee
from app.db.models.enums import AssetStatus
from app.db.models.project import Project

ASSET_TEMPLATES: list[tuple[str, str, int]] = [
    ("Mobile Crane", "Plant", 90),
    ("Excavator", "Plant", 90),
    ("Scaffold Tower", "Access Equipment", 30),
    ("Site Generator", "Plant", 180),
    ("Forklift", "Plant", 90),
    ("Elevated Work Platform (EWP)", "Access Equipment", 90),
    ("Site Office Fire Extinguisher", "Safety Equipment", 180),
    ("Portable Power Tool Set", "Small Plant", 180),
    ("First Aid Station", "Safety Equipment", 90),
    ("Concrete Vibrator", "Small Plant", 180),
    ("Site Ute", "Vehicle", 180),
    ("Water Pump", "Plant", 180),
]


def generate_assets(
    session: Session, rng: random.Random, fake: Faker, company: Company,
    projects: list[Project], employees: list[Employee], count: int = 60,
) -> list[Asset]:
    supervisors = [e for e in employees if e.job_title in ("Site Supervisor", "Site Foreman")]

    assets = []
    for i in range(1, count + 1):
        name, category, frequency = rng.choice(ASSET_TEMPLATES)
        # bound so next_inspection_due stays in the future for baseline (non-planted)
        # assets — only the deliberately planted ones should read as overdue
        today = dt.date.today()
        window_start = today - dt.timedelta(days=max(frequency - 14, 1))
        last_inspection = fake.date_between(start_date=window_start, end_date=today)
        next_due = last_inspection + dt.timedelta(days=frequency)

        asset = Asset(
            company_id=company.id,
            project_id=rng.choice(projects).id if rng.random() < 0.7 else None,
            asset_tag=f"AST-{i:04d}",
            name=name,
            category=category,
            location=fake.street_name(),
            last_inspection_date=last_inspection,
            inspection_frequency_days=frequency,
            next_inspection_due=next_due,
            status=rng.choices(
                [AssetStatus.in_service, AssetStatus.under_maintenance, AssetStatus.decommissioned],
                weights=[8, 1, 1],
            )[0],
            responsible_id=rng.choice(supervisors).id if supervisors else None,
        )
        session.add(asset)
        assets.append(asset)

    session.flush()
    return assets
