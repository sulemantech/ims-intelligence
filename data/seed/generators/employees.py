import datetime as dt
import random

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.company import Company
from app.db.models.employee import Employee
from app.db.models.enums import EmploymentType

# (department, job_title, count, employment_type)
ROLE_PLAN: list[tuple[str, str, int, EmploymentType]] = [
    ("Executive", "Managing Director", 1, EmploymentType.full_time),
    ("HSEQ", "HSEQ Manager", 1, EmploymentType.full_time),
    ("HSEQ", "Safety Officer", 2, EmploymentType.full_time),
    ("HSEQ", "Environmental Advisor", 1, EmploymentType.full_time),
    ("HSEQ", "Training Coordinator", 1, EmploymentType.full_time),
    ("Quality", "Quality Manager", 1, EmploymentType.full_time),
    ("Quality", "Quality Officer", 2, EmploymentType.full_time),
    ("Project Delivery", "Project Manager", 5, EmploymentType.full_time),
    ("Project Delivery", "Project Engineer", 3, EmploymentType.full_time),
    ("Site Operations", "Site Supervisor", 5, EmploymentType.full_time),
    ("Site Operations", "Site Foreman", 3, EmploymentType.full_time),
    ("Site Operations", "Leading Hand", 2, EmploymentType.full_time),
    ("Site Operations", "Plant Operator", 3, EmploymentType.contractor),
    ("Site Operations", "Labourer", 6, EmploymentType.contractor),
    ("Engineering", "Design Engineer", 2, EmploymentType.full_time),
    ("Procurement", "Procurement Manager", 1, EmploymentType.full_time),
    ("Procurement", "Procurement Officer", 1, EmploymentType.full_time),
    ("Procurement", "Supplier Coordinator", 1, EmploymentType.full_time),
    ("Administration", "Office Manager", 1, EmploymentType.full_time),
    ("Administration", "HR Coordinator", 1, EmploymentType.full_time),
    ("Administration", "Administrator", 2, EmploymentType.part_time),
]

# job_title -> job_title of direct manager ("" = the Managing Director)
REPORTS_TO: dict[str, str] = {
    "HSEQ Manager": "Managing Director",
    "Quality Manager": "Managing Director",
    "Procurement Manager": "Managing Director",
    "Office Manager": "Managing Director",
    "Project Manager": "Managing Director",  # first PM only; others reassigned to it below
    "Safety Officer": "HSEQ Manager",
    "Environmental Advisor": "HSEQ Manager",
    "Training Coordinator": "HSEQ Manager",
    "Quality Officer": "Quality Manager",
    "Project Engineer": "Project Manager",
    "Design Engineer": "Project Manager",
    "Site Supervisor": "Project Manager",
    "Site Foreman": "Site Supervisor",
    "Leading Hand": "Site Supervisor",
    "Plant Operator": "Site Supervisor",
    "Labourer": "Site Supervisor",
    "Procurement Officer": "Procurement Manager",
    "Supplier Coordinator": "Procurement Manager",
    "HR Coordinator": "Office Manager",
    "Administrator": "Office Manager",
}


def generate_employees(session: Session, rng: random.Random, fake: Faker, company: Company) -> list[Employee]:
    by_title: dict[str, list[Employee]] = {}
    employees: list[Employee] = []
    used_emails: set[str] = set()

    def make_email(first: str, last: str) -> str:
        base = f"{first}.{last}".lower().replace(" ", "")
        email = f"{base}@southernbuild.com.au"
        n = 1
        while email in used_emails:
            n += 1
            email = f"{base}{n}@southernbuild.com.au"
        used_emails.add(email)
        return email

    for department, title, count, employment_type in ROLE_PLAN:
        for _ in range(count):
            first, last = fake.first_name(), fake.last_name()
            start_date = fake.date_between(start_date="-8y", end_date="-2M")
            employee = Employee(
                company_id=company.id,
                first_name=first,
                last_name=last,
                email=make_email(first, last),
                job_title=title,
                department=department,
                employment_type=employment_type,
                start_date=start_date,
                end_date=None,
                is_active=True,
            )
            session.add(employee)
            employees.append(employee)
            by_title.setdefault(title, []).append(employee)

    session.flush()

    # Wire manager_id from REPORTS_TO, round-robin across multi-person roles
    counters: dict[str, int] = {}
    project_managers = by_title.get("Project Manager", [])
    site_supervisors = by_title.get("Site Supervisor", [])

    for department, title, count, _ in ROLE_PLAN:
        manager_title = REPORTS_TO.get(title)
        if manager_title is None:
            continue

        for emp in by_title[title]:
            if title == "Project Manager":
                # first PM is the senior/delivery lead reporting to the MD;
                # the rest report to that lead
                lead = project_managers[0]
                emp.manager_id = by_title["Managing Director"][0].id if emp is lead else lead.id
                continue

            pool = (
                project_managers if manager_title == "Project Manager"
                else site_supervisors if manager_title == "Site Supervisor"
                else by_title.get(manager_title)
            )
            if not pool:
                continue
            idx = counters.get(title, 0) % len(pool)
            counters[title] = idx + 1
            emp.manager_id = pool[idx].id

    session.flush()
    return employees
