import datetime as dt
import random

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.company import Company
from app.db.models.employee import Employee
from app.db.models.enums import IncidentCategory, IncidentSeverity, IncidentStatus
from app.db.models.project import Project
from app.db.models.incident import Incident

INCIDENT_TEMPLATES: dict[IncidentCategory, list[str]] = {
    IncidentCategory.safety: [
        "Worker slipped on wet surface near site entrance",
        "Near miss: load swung unexpectedly during crane lift",
        "Minor laceration from hand tool use",
        "Worker struck by reversing vehicle (no injury)",
        "Scaffold guardrail found missing during inspection",
        "Employee reported symptoms of heat stress",
    ],
    IncidentCategory.environmental: [
        "Fuel spill from generator refuelling",
        "Sediment-laden runoff entered street drain",
        "Dust complaint from adjacent resident",
        "Waste skip overflow onto site boundary",
    ],
    IncidentCategory.quality: [
        "Concrete pour rejected for slump non-conformance",
        "Incorrect fixings used on structural connection",
        "Rework required on non-compliant weld",
    ],
    IncidentCategory.security: [
        "Unauthorised access through site perimeter fence",
        "Tool theft reported from site compound",
    ],
}

LOCATIONS = ["Site entrance", "Level 2 slab edge", "Loading dock", "Site compound", "Boundary fence line",
             "Car park area", "Excavation zone", "Amenities block"]


def generate_incidents(
    session: Session, rng: random.Random, fake: Faker, company: Company,
    projects: list[Project], employees: list[Employee], count: int = 30,
) -> list[Incident]:
    incidents = []
    for _ in range(count):
        category = rng.choices(
            [IncidentCategory.safety, IncidentCategory.environmental, IncidentCategory.quality,
             IncidentCategory.security],
            weights=[6, 2, 2, 1],
        )[0]
        severity = rng.choices(
            [IncidentSeverity.minor, IncidentSeverity.moderate, IncidentSeverity.major, IncidentSeverity.critical],
            weights=[6, 3, 2, 1],
        )[0]
        status = rng.choices(
            [IncidentStatus.closed, IncidentStatus.investigating, IncidentStatus.reported], weights=[6, 2, 2]
        )[0]
        incident_date = fake.date_between(start_date="-18M", end_date="today")

        incident = Incident(
            company_id=company.id,
            project_id=rng.choice(projects).id,
            reported_by_id=rng.choice(employees).id,
            incident_date=incident_date,
            category=category,
            severity=severity,
            description=rng.choice(INCIDENT_TEMPLATES[category]),
            location=rng.choice(LOCATIONS),
            status=status,
            root_cause="Investigation identified inadequate task-specific hazard control." if status == IncidentStatus.closed else None,
            recurrence_group_id=None,
        )
        session.add(incident)
        incidents.append(incident)

    session.flush()
    return incidents
