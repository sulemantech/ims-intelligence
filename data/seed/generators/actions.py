import datetime as dt
import random

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.action import CorrectiveAction
from app.db.models.asset import Asset
from app.db.models.audit import Audit
from app.db.models.company import Company
from app.db.models.complaint import Complaint
from app.db.models.employee import Employee
from app.db.models.enums import ActionPriority, ActionStatus, SourceType
from app.db.models.incident import Incident
from app.db.models.risk import Risk

ASSIGNEE_TITLES = ["HSEQ Manager", "Safety Officer", "Quality Manager", "Quality Officer", "Site Supervisor",
                    "Project Manager", "Environmental Advisor"]

TITLE_TEMPLATES: dict[SourceType, list[str]] = {
    SourceType.incident: ["Implement corrective control following incident", "Close out incident investigation findings",
                           "Retrain crew following incident"],
    SourceType.risk: ["Implement additional risk control measure", "Review and update risk treatment plan"],
    SourceType.audit: ["Close out audit non-conformance", "Address audit finding"],
    SourceType.complaint: ["Implement corrective measure for client complaint", "Follow up client complaint resolution"],
    SourceType.inspection: ["Rectify asset inspection defect", "Schedule overdue asset maintenance"],
}


def generate_corrective_actions(
    session: Session, rng: random.Random, fake: Faker, company: Company, employees: list[Employee],
    incidents: list[Incident], risks: list[Risk], audits: list[Audit], complaints: list[Complaint],
    assets: list[Asset], count: int = 50,
) -> list[CorrectiveAction]:
    assignees = [e for e in employees if e.job_title in ASSIGNEE_TITLES]

    source_pools: dict[SourceType, list] = {
        SourceType.incident: incidents,
        SourceType.risk: risks,
        SourceType.audit: [a for a in audits if a.status.value == "completed"],
        SourceType.complaint: complaints,
        SourceType.inspection: assets,
    }
    weights = {SourceType.incident: 40, SourceType.risk: 25, SourceType.audit: 15,
               SourceType.complaint: 10, SourceType.inspection: 10}

    actions = []
    for _ in range(count):
        source_type = rng.choices(list(weights.keys()), weights=list(weights.values()))[0]
        pool = source_pools[source_type]
        if not pool:
            source_type = SourceType.incident
            pool = incidents
        source = rng.choice(pool)

        status = rng.choices(
            [ActionStatus.completed, ActionStatus.in_progress, ActionStatus.open], weights=[4, 3, 3]
        )[0]
        created_date = fake.date_between(start_date="-1y", end_date="-7d")
        completed_date = None
        if status == ActionStatus.completed:
            # completed actions can have been due (and closed out) any time in the past
            due_date = created_date + dt.timedelta(days=rng.randint(14, 60))
            completed_date = due_date - dt.timedelta(days=rng.randint(0, 10))
            if completed_date < created_date:
                completed_date = created_date + dt.timedelta(days=1)
        else:
            # still-open actions must default to NOT overdue — only the deliberately
            # planted problems should have a past due_date; everything else gets a
            # future one so `overdue_only` isn't drowned out by generation noise.
            due_date = dt.date.today() + dt.timedelta(days=rng.randint(7, 60))

        action = CorrectiveAction(
            company_id=company.id,
            source_type=source_type,
            source_id=source.id,
            title=rng.choice(TITLE_TEMPLATES[source_type]),
            description=f"Corrective action raised from {source_type.value} record #{source.id}.",
            assigned_to_id=rng.choice(assignees).id if assignees else None,
            priority=rng.choices([ActionPriority.low, ActionPriority.medium, ActionPriority.high], weights=[3, 5, 2])[0],
            due_date=due_date,
            status=status,
            completed_date=completed_date,
        )
        session.add(action)
        actions.append(action)

    session.flush()
    return actions
