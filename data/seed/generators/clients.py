import datetime as dt
import random

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.client import Client
from app.db.models.company import Company
from app.db.models.enums import ClientStatus

CLIENT_NAMES = [
    "Meridian Property Group",
    "Coastal Retail Holdings",
    "Northgate Logistics",
    "Everline Health Precinct",
    "Summit Education Trust",
    "Harbourview City Council",
    "Fairfield Residential Developments",
    "Ridgeline Mining Co.",
    "Bluewater Utilities",
    "Aurora Hospitality Group",
]


def generate_clients(session: Session, rng: random.Random, fake: Faker, company: Company) -> list[Client]:
    clients = []
    for name in CLIENT_NAMES:
        status = rng.choices(
            [ClientStatus.active, ClientStatus.inactive, ClientStatus.prospect],
            weights=[7, 2, 1],
        )[0]
        start = fake.date_between(start_date="-6y", end_date="-3M")
        contract_end = None
        if status != ClientStatus.prospect:
            contract_end = start + dt.timedelta(days=rng.randint(365, 365 * 4))

        client = Client(
            company_id=company.id,
            name=name,
            contact_email=f"contracts@{name.lower().split()[0].strip('.')}.com.au",
            contract_start=start if status != ClientStatus.prospect else None,
            contract_end=contract_end,
            status=status,
        )
        session.add(client)
        clients.append(client)

    session.flush()
    return clients
