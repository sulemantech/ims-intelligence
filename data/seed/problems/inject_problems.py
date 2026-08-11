"""Mutates a subset of the already-generated "clean" dataset into the known,
deliberately-planted compliance problems that are this project's ground truth.

Every mutation is recorded as a ground-truth entry so `eval/ground_truth_eval.py`
can check whether the agent actually finds them. Problem dates are always set
strictly in the past relative to the seed run, so they stay valid "problems"
indefinitely — no re-seeding needed just because time passed.
"""

import datetime as dt
import random
from dataclasses import dataclass, field

from sqlalchemy.orm import Session

from app.db.models.asset import Asset
from app.db.models.complaint import Complaint
from app.db.models.document import Document
from app.db.models.enums import (
    ActionStatus,
    ComplaintStatus,
    DocumentStatus,
    FieldReportStatus,
    IncidentCategory,
    SupplierStatus,
    TrainingStatus,
)
from app.db.models.field_report import FieldReport
from app.db.models.action import CorrectiveAction
from app.db.models.incident import Incident
from app.db.models.risk import Risk
from app.db.models.supplier import Supplier
from app.db.models.training import TrainingRecord


@dataclass
class GroundTruthEntry:
    problem_code: str
    category: str
    table: str
    record_id: int
    expected_severity: str
    description: str


@dataclass
class InjectionInputs:
    training_records: list[TrainingRecord]
    risks: list[Risk]
    incidents: list[Incident]
    corrective_actions: list[CorrectiveAction]
    assets: list[Asset]
    documents: list[Document]
    suppliers: list[Supplier]
    field_reports: list[FieldReport]
    complaints: list[Complaint]


def inject_problems(
    session: Session, rng: random.Random, as_of: dt.date, data: InjectionInputs
) -> list[GroundTruthEntry]:
    entries: list[GroundTruthEntry] = []

    entries += _inject_expired_training(rng, as_of, data.training_records)
    entries += _inject_overdue_actions(rng, as_of, data.corrective_actions)
    entries += _inject_unreviewed_high_risks(rng, as_of, data.risks)
    entries += _inject_overdue_asset_inspections(rng, as_of, data.assets)
    entries += _inject_recurring_incidents(rng, as_of, data.incidents)
    entries += _inject_outdated_documents(rng, as_of, data.documents)
    entries += _inject_poor_supplier(rng, data.suppliers)
    entries += _inject_incomplete_field_reports(rng, data.field_reports)
    entries += _inject_unresolved_complaints(rng, as_of, data.complaints)

    session.flush()
    return entries


def _inject_expired_training(rng: random.Random, as_of: dt.date, records: list[TrainingRecord]) -> list[GroundTruthEntry]:
    candidates = [r for r in records if r.expiry_date is not None]
    chosen = rng.sample(candidates, k=min(5, len(candidates)))
    entries = []
    for i, record in enumerate(chosen, start=1):
        record.expiry_date = as_of - dt.timedelta(days=rng.randint(10, 90))
        record.status = TrainingStatus.expired
        record.planted_problem_code = f"expired_training_{i:02d}"
        entries.append(GroundTruthEntry(
            problem_code=record.planted_problem_code, category="training", table="training_records",
            record_id=record.id, expected_severity="high",
            description=f"Training record {record.id} certificate expired {record.expiry_date.isoformat()}.",
        ))
    return entries


def _inject_overdue_actions(rng: random.Random, as_of: dt.date, actions: list[CorrectiveAction]) -> list[GroundTruthEntry]:
    candidates = [a for a in actions if a.status != ActionStatus.completed]
    chosen = rng.sample(candidates, k=min(3, len(candidates)))
    entries = []
    for i, action in enumerate(chosen, start=1):
        action.due_date = as_of - dt.timedelta(days=rng.randint(7, 21))
        action.status = ActionStatus.overdue
        action.completed_date = None
        action.planted_problem_code = f"overdue_action_{i:02d}"
        entries.append(GroundTruthEntry(
            problem_code=action.planted_problem_code, category="corrective_action", table="corrective_actions",
            record_id=action.id, expected_severity="high",
            description=f"Corrective action {action.id} ('{action.title}') overdue since {action.due_date.isoformat()}.",
        ))
    return entries


def _inject_unreviewed_high_risks(rng: random.Random, as_of: dt.date, risks: list[Risk]) -> list[GroundTruthEntry]:
    candidates = [r for r in risks if r.risk_rating.value in ("high", "critical")]
    chosen = rng.sample(candidates, k=min(2, len(candidates)))
    entries = []
    for i, risk in enumerate(chosen, start=1):
        frequency = risk.review_frequency_days or 90
        risk.last_review_date = as_of - dt.timedelta(days=frequency + rng.randint(15, 60))
        risk.planted_problem_code = f"risk_review_overdue_{i:02d}"
        entries.append(GroundTruthEntry(
            problem_code=risk.planted_problem_code, category="risk", table="risks",
            record_id=risk.id, expected_severity="high",
            description=f"High/critical risk {risk.id} ('{risk.title}') not reviewed since {risk.last_review_date.isoformat()}.",
        ))
    return entries


def _inject_overdue_asset_inspections(rng: random.Random, as_of: dt.date, assets: list[Asset]) -> list[GroundTruthEntry]:
    chosen = rng.sample(assets, k=min(4, len(assets)))
    entries = []
    for i, asset in enumerate(chosen, start=1):
        asset.next_inspection_due = as_of - dt.timedelta(days=rng.randint(5, 45))
        asset.planted_problem_code = f"asset_inspection_overdue_{i:02d}"
        entries.append(GroundTruthEntry(
            problem_code=asset.planted_problem_code, category="asset", table="assets",
            record_id=asset.id, expected_severity="medium",
            description=f"Asset {asset.asset_tag} ('{asset.name}') inspection overdue since {asset.next_inspection_due.isoformat()}.",
        ))
    return entries


def _inject_recurring_incidents(rng: random.Random, as_of: dt.date, incidents: list[Incident]) -> list[GroundTruthEntry]:
    candidates = [i for i in incidents if i.category == IncidentCategory.safety]
    chosen = rng.sample(candidates, k=min(3, len(candidates)))
    group_id = "recurring_incident_group_01"
    location = "Site entrance"
    entries = []
    for i, incident in enumerate(chosen, start=1):
        incident.location = location
        incident.recurrence_group_id = group_id
        incident.incident_date = as_of - dt.timedelta(days=rng.randint(5, 90))
        incident.planted_problem_code = f"recurring_incident_{i:02d}"
        entries.append(GroundTruthEntry(
            problem_code=incident.planted_problem_code, category="incident", table="incidents",
            record_id=incident.id, expected_severity="high",
            description=f"Incident {incident.id} is part of a recurring safety incident pattern at '{location}' "
                        f"(group {group_id}).",
        ))
    return entries


def _inject_outdated_documents(rng: random.Random, as_of: dt.date, documents: list[Document]) -> list[GroundTruthEntry]:
    chosen = rng.sample(documents, k=min(2, len(documents)))
    entries = []
    for i, document in enumerate(chosen, start=1):
        document.next_review_date = as_of - dt.timedelta(days=rng.randint(30, 180))
        document.status = DocumentStatus.outdated
        document.planted_problem_code = f"outdated_document_{i:02d}"
        entries.append(GroundTruthEntry(
            problem_code=document.planted_problem_code, category="document", table="documents",
            record_id=document.id, expected_severity="medium",
            description=f"Document {document.document_code} ('{document.title}') overdue for review since "
                        f"{document.next_review_date.isoformat()}.",
        ))
    return entries


def _inject_poor_supplier(rng: random.Random, suppliers: list[Supplier]) -> list[GroundTruthEntry]:
    chosen = rng.sample(suppliers, k=1)
    entries = []
    for supplier in chosen:
        supplier.performance_rating = 1.6
        supplier.status = SupplierStatus.under_review
        supplier.planted_problem_code = "poor_supplier_01"
        entries.append(GroundTruthEntry(
            problem_code=supplier.planted_problem_code, category="supplier", table="suppliers",
            record_id=supplier.id, expected_severity="medium",
            description=f"Supplier {supplier.id} ('{supplier.name}') has a poor performance rating "
                        f"({supplier.performance_rating}).",
        ))
    return entries


def _inject_incomplete_field_reports(rng: random.Random, reports: list[FieldReport]) -> list[GroundTruthEntry]:
    chosen = rng.sample(reports, k=min(4, len(reports)))
    entries = []
    for i, report in enumerate(chosen, start=1):
        report.status = FieldReportStatus.incomplete
        report.missing_fields = rng.sample(["photos", "weather_conditions", "crew_count", "supervisor_signoff",
                                             "hazard_notes"], k=rng.randint(1, 3))
        report.planted_problem_code = f"incomplete_field_report_{i:02d}"
        entries.append(GroundTruthEntry(
            problem_code=report.planted_problem_code, category="field_report", table="field_reports",
            record_id=report.id, expected_severity="low",
            description=f"Field report {report.id} is missing required fields: {report.missing_fields}.",
        ))
    return entries


def _inject_unresolved_complaints(rng: random.Random, as_of: dt.date, complaints: list[Complaint]) -> list[GroundTruthEntry]:
    chosen = rng.sample(complaints, k=min(2, len(complaints)))
    entries = []
    for i, complaint in enumerate(chosen, start=1):
        complaint.received_date = as_of - dt.timedelta(days=rng.randint(20, 45))
        complaint.status = rng.choice([ComplaintStatus.open, ComplaintStatus.investigating])
        complaint.resolution_date = None
        complaint.planted_problem_code = f"unresolved_complaint_{i:02d}"
        entries.append(GroundTruthEntry(
            problem_code=complaint.planted_problem_code, category="complaint", table="complaints",
            record_id=complaint.id, expected_severity="medium",
            description=f"Complaint {complaint.id} unresolved since {complaint.received_date.isoformat()} "
                        f"(exceeds SLA).",
        ))
    return entries
