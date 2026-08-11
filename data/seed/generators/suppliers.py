import datetime as dt
import random
from decimal import Decimal

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.company import Company
from app.db.models.employee import Employee
from app.db.models.enums import SupplierStatus
from app.db.models.supplier import Supplier, SupplierEvaluation

SUPPLIER_TEMPLATES: list[tuple[str, str]] = [
    ("Statewide Concrete Supplies", "Concrete"), ("Ironbark Steel Fabrication", "Structural Steel"),
    ("Precision Electrical Contractors", "Electrical"), ("FlowTech Plumbing & Hydraulics", "Plumbing"),
    ("Apex Scaffolding Services", "Scaffolding"), ("Summit Crane Hire", "Plant Hire"),
    ("Coastal Earthworks & Excavation", "Earthworks"), ("Bluechip Formwork Solutions", "Formwork"),
    ("Nationwide Timber & Hardware", "Materials Supply"), ("SafeGuard PPE Distributors", "Safety Equipment"),
    ("Reliable Waste Management", "Waste Services"), ("Metro Glass & Glazing", "Glazing"),
    ("Precision Painting Contractors", "Painting"), ("Southern Roofing Specialists", "Roofing"),
    ("Advantage Traffic Management", "Traffic Control"), ("Greenline Landscaping", "Landscaping"),
    ("Titan Fire Protection Services", "Fire Services"), ("ClearView Survey & Geotech", "Surveying"),
    ("Momentum Plant Maintenance", "Plant Maintenance"), ("Horizon HVAC Contractors", "Mechanical"),
    ("Vantage Demolition Services", "Demolition"), ("Coastal Tiling & Finishes", "Finishes"),
    ("Trueline Fencing Contractors", "Fencing"), ("Prime Insulation Solutions", "Insulation"),
    ("Anchor Geotechnical Services", "Geotechnical"),
]


def generate_suppliers(
    session: Session, rng: random.Random, fake: Faker, company: Company, employees: list[Employee],
) -> tuple[list[Supplier], list[SupplierEvaluation]]:
    procurement_staff = [e for e in employees if e.department == "Procurement"]

    suppliers = []
    for name, category in SUPPLIER_TEMPLATES:
        contract_start = fake.date_between(start_date="-5y", end_date="-6M")
        rating = round(rng.triangular(2.0, 5.0, 4.2), 2)
        supplier = Supplier(
            company_id=company.id,
            name=name,
            category=category,
            abn=fake.numerify("## ### ### ###"),
            contract_start=contract_start,
            contract_end=contract_start + dt.timedelta(days=rng.randint(365, 365 * 4)),
            performance_rating=Decimal(str(rating)),
            last_evaluation_date=fake.date_between(start_date="-9M", end_date="-1M"),
            status=rng.choices(
                [SupplierStatus.active, SupplierStatus.under_review, SupplierStatus.suspended], weights=[8, 1, 1]
            )[0],
        )
        session.add(supplier)
        suppliers.append(supplier)

    session.flush()

    evaluations = []
    for supplier in suppliers:
        for _ in range(rng.randint(1, 3)):
            eval_date = fake.date_between(start_date=supplier.contract_start, end_date="today")
            evaluation = SupplierEvaluation(
                company_id=company.id,
                supplier_id=supplier.id,
                evaluation_date=eval_date,
                score=Decimal(str(round(rng.triangular(2.0, 5.0, 4.0), 2))),
                notes="Routine supplier performance review.",
                evaluator_id=rng.choice(procurement_staff).id if procurement_staff else None,
            )
            session.add(evaluation)
            evaluations.append(evaluation)

    session.flush()
    return suppliers, evaluations
