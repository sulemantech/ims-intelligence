import datetime as dt
import random

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.employee import Employee
from app.db.models.project import Project, ProjectAssignment

SITE_ROLE_TITLES = ["Site Foreman", "Leading Hand", "Plant Operator", "Labourer"]


def generate_project_assignments(
    session: Session, rng: random.Random, fake: Faker, projects: list[Project], employees: list[Employee]
) -> list[ProjectAssignment]:
    by_title: dict[str, list[Employee]] = {}
    for emp in employees:
        by_title.setdefault(emp.job_title, []).append(emp)

    assignments: list[ProjectAssignment] = []

    def add(project: Project, employee: Employee, role: str) -> None:
        project_end = project.actual_end_date or project.planned_end_date
        end_date = None
        if project.status.value == "completed":
            end_date = project_end
        assignment = ProjectAssignment(
            company_id=project.company_id,
            project_id=project.id,
            employee_id=employee.id,
            role_on_project=role,
            start_date=project.start_date,
            end_date=end_date,
        )
        session.add(assignment)
        assignments.append(assignment)

    for project in projects:
        pm = next((e for e in employees if e.id == project.project_manager_id), None)
        if pm:
            add(project, pm, "Project Manager")

        if by_title.get("Project Engineer"):
            add(project, rng.choice(by_title["Project Engineer"]), "Project Engineer")

        if by_title.get("Site Supervisor"):
            add(project, rng.choice(by_title["Site Supervisor"]), "Site Supervisor")

        site_crew_size = rng.randint(3, 7)
        crew_pool = [e for title in SITE_ROLE_TITLES for e in by_title.get(title, [])]
        crew = rng.sample(crew_pool, k=min(site_crew_size, len(crew_pool)))
        for employee in crew:
            add(project, employee, employee.job_title)

    session.flush()
    return assignments
