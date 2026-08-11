"""Populate the database with one interconnected synthetic company and write
the ground-truth list of deliberately planted compliance problems.

Usage (from the repo root, with `backend` on PYTHONPATH so `app.*` resolves):

    PYTHONPATH=backend backend/.venv/Scripts/python -m data.seed.seed_data --seed 42
"""

import argparse
import dataclasses
import datetime as dt
import pathlib

import yaml
from sqlalchemy import text

from app.db.models import (  # noqa: F401  (ensures metadata is populated)
    Company,
)
from app.db.session import SessionLocal

from data.seed.generators.actions import generate_corrective_actions
from data.seed.generators.assets import generate_assets
from data.seed.generators.audits import generate_audits
from data.seed.generators.clients import generate_clients
from data.seed.generators.company import generate_company
from data.seed.generators.complaints import generate_complaints
from data.seed.generators.documents import generate_documents
from data.seed.generators.employees import generate_employees
from data.seed.generators.field_reports import generate_field_reports
from data.seed.generators.incidents import generate_incidents
from data.seed.generators.project_assignments import generate_project_assignments
from data.seed.generators.projects import generate_projects
from data.seed.generators.risks import generate_risks
from data.seed.generators.suppliers import generate_suppliers
from data.seed.generators.training import generate_training_courses, generate_training_records
from data.seed.generators.users import generate_users
from data.seed.problems.inject_problems import InjectionInputs, inject_problems
from data.seed.rng import make_rng

GROUND_TRUTH_PATH = pathlib.Path(__file__).parent / "ground_truth.yaml"

TABLES_TO_TRUNCATE = [
    "agent_audit_records", "corrective_actions", "complaints", "field_reports", "audits",
    "kb_chunks", "kb_documents", "documents", "supplier_evaluations", "suppliers", "assets",
    "incidents", "risks", "training_records", "training_courses", "project_assignments",
    "projects", "users", "employees", "clients", "companies",
]


def reset_database(session) -> None:
    session.execute(text(f"TRUNCATE TABLE {', '.join(TABLES_TO_TRUNCATE)} RESTART IDENTITY CASCADE"))
    session.commit()


def run(seed: int, as_of: dt.date) -> None:
    rng, fake = make_rng(seed)
    session = SessionLocal()
    try:
        reset_database(session)

        company = generate_company(session, rng, fake)
        clients = generate_clients(session, rng, fake, company)
        employees = generate_employees(session, rng, fake, company)
        projects = generate_projects(session, rng, fake, company, clients, employees)
        generate_project_assignments(session, rng, fake, projects, employees)

        courses = generate_training_courses(session, rng, fake, company)
        training_records = generate_training_records(session, rng, fake, company, employees, courses)

        risks = generate_risks(session, rng, fake, company, projects, employees)
        incidents = generate_incidents(session, rng, fake, company, projects, employees)
        assets = generate_assets(session, rng, fake, company, projects, employees)
        suppliers, _supplier_evaluations = generate_suppliers(session, rng, fake, company, employees)
        documents = generate_documents(session, rng, fake, company, employees)
        field_reports = generate_field_reports(session, rng, fake, company, projects, employees)
        audits = generate_audits(session, rng, fake, company)
        complaints = generate_complaints(session, rng, fake, company, clients, projects)

        corrective_actions = generate_corrective_actions(
            session, rng, fake, company, employees, incidents, risks, audits, complaints, assets
        )

        generate_users(session, rng, fake, company, employees)

        ground_truth = inject_problems(
            session, rng, as_of,
            InjectionInputs(
                training_records=training_records, risks=risks, incidents=incidents,
                corrective_actions=corrective_actions, assets=assets, documents=documents,
                suppliers=suppliers, field_reports=field_reports, complaints=complaints,
            ),
        )

        session.commit()

        write_ground_truth(seed, as_of, ground_truth)
        print(f"Seed complete. {len(ground_truth)} planted problems written to {GROUND_TRUTH_PATH}")
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def write_ground_truth(seed: int, as_of: dt.date, entries: list) -> None:
    payload = {
        "seed": seed,
        "as_of": as_of.isoformat(),
        "problem_count": len(entries),
        "problems": [dataclasses.asdict(e) for e in entries],
    }
    GROUND_TRUTH_PATH.write_text(yaml.dump(payload, sort_keys=False), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    run(args.seed, dt.date.today())
