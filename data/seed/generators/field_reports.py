import datetime as dt
import random

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.company import Company
from app.db.models.employee import Employee
from app.db.models.enums import FieldReportStatus, FieldReportType
from app.db.models.field_report import FieldReport
from app.db.models.project import Project

REPORT_CONTENT: dict[FieldReportType, list[str]] = {
    FieldReportType.daily_site_report: [
        "Crew of 6 on site. Concrete pour to slab level 3 completed. No incidents.",
        "Wet weather delayed excavation works by half day. Site secured.",
        "Steel erection progressed on grid lines A-D. All checks passed.",
    ],
    FieldReportType.safety_inspection: [
        "Weekly site safety walk completed. Two minor housekeeping items raised.",
        "Scaffold inspection tag renewed. No defects found.",
        "PPE compliance spot check across all active work fronts.",
    ],
    FieldReportType.incident_observation: [
        "Observed near miss during material unloading, crew briefed on site.",
        "Unsafe act observed and corrected on site: unsecured ladder.",
    ],
    FieldReportType.quality_check: [
        "Concrete slump test recorded within tolerance.",
        "Rebar cover check completed prior to pour, all conforming.",
    ],
}

MISSING_FIELD_OPTIONS = ["photos", "weather_conditions", "crew_count", "supervisor_signoff", "hazard_notes"]


def generate_field_reports(
    session: Session, rng: random.Random, fake: Faker, company: Company,
    projects: list[Project], employees: list[Employee], count: int = 160,
) -> list[FieldReport]:
    site_staff = [e for e in employees if e.department == "Site Operations"]
    # "planned" projects haven't started yet, so there's no site activity to report on
    started_projects = [p for p in projects if p.status.value != "planned"]

    reports = []
    for _ in range(count):
        project = rng.choice(started_projects)
        report_type = rng.choices(
            [FieldReportType.daily_site_report, FieldReportType.safety_inspection,
             FieldReportType.incident_observation, FieldReportType.quality_check],
            weights=[6, 3, 1, 2],
        )[0]
        today = dt.date.today()
        window_start = max(project.start_date, today - dt.timedelta(days=365))
        window_end = min(project.actual_end_date or today, today)
        if window_end <= window_start:
            window_end = window_start + dt.timedelta(days=1)
        report_date = fake.date_between(start_date=window_start, end_date=window_end)

        report = FieldReport(
            company_id=company.id,
            project_id=project.id,
            submitted_by_id=rng.choice(site_staff).id if site_staff else None,
            report_date=report_date,
            report_type=report_type,
            content=rng.choice(REPORT_CONTENT[report_type]),
            status=FieldReportStatus.complete,
            missing_fields=None,
            photos_attached=rng.random() < 0.7,
        )
        session.add(report)
        reports.append(report)

    session.flush()
    return reports
