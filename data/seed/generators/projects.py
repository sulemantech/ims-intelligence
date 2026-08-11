import datetime as dt
import random
from decimal import Decimal

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.client import Client
from app.db.models.company import Company
from app.db.models.employee import Employee
from app.db.models.enums import ProjectStatus, ProjectType, RiskRating
from app.db.models.project import Project

PROJECT_NAMES = [
    "Meridian Tower Fit-Out", "Coastal Retail Refurbishment", "Northgate Distribution Centre",
    "Everline Health Precinct Expansion", "Summit Campus Stage 2", "Harbourview Civic Upgrade",
    "Fairfield Residential Estate", "Ridgeline Site Access Road", "Bluewater Treatment Facility",
    "Aurora Hotel Refresh", "Meridian Carpark Extension", "Coastal Logistics Hub",
    "Northgate Cold Storage Build", "Everline Ambulatory Wing", "Summit Sports Facility",
]


def generate_projects(
    session: Session,
    rng: random.Random,
    fake: Faker,
    company: Company,
    clients: list[Client],
    employees: list[Employee],
) -> list[Project]:
    project_managers = [e for e in employees if e.job_title == "Project Manager"]
    contactable_clients = [c for c in clients if c.status.value != "prospect"]

    projects = []
    for i, name in enumerate(PROJECT_NAMES, start=1):
        client = rng.choice(contactable_clients)
        status = rng.choices(
            [ProjectStatus.active, ProjectStatus.completed, ProjectStatus.planned, ProjectStatus.on_hold],
            weights=[6, 5, 2, 1],
        )[0]

        start_date = fake.date_between(start_date="-3y", end_date="-1M")
        planned_end = start_date + dt.timedelta(days=rng.randint(90, 540))
        actual_end = None
        if status == ProjectStatus.completed:
            actual_end = planned_end + dt.timedelta(days=rng.randint(-20, 45))
        elif status == ProjectStatus.planned:
            start_date = fake.date_between(start_date="+1M", end_date="+4M")
            planned_end = start_date + dt.timedelta(days=rng.randint(90, 540))

        project = Project(
            company_id=company.id,
            client_id=client.id,
            name=name,
            code=f"PRJ-{start_date.year}-{i:03d}",
            project_type=rng.choice(list(ProjectType)),
            status=status,
            site_address=fake.address().replace("\n", ", "),
            start_date=start_date,
            planned_end_date=planned_end,
            actual_end_date=actual_end,
            project_manager_id=rng.choice(project_managers).id,
            risk_rating=rng.choices(
                [RiskRating.low, RiskRating.medium, RiskRating.high, RiskRating.critical],
                weights=[3, 5, 3, 1],
            )[0],
            contract_value=Decimal(rng.randrange(150_000, 8_000_000, 5_000)),
        )
        session.add(project)
        projects.append(project)

    session.flush()
    return projects
