import datetime as dt
import random

from faker import Faker
from sqlalchemy.orm import Session

from app.db.models.company import Company
from app.db.models.document import Document
from app.db.models.employee import Employee
from app.db.models.enums import DocumentStatus, DocumentType

# (document_type, title, department, review_frequency_months)
DOCUMENT_TEMPLATES: list[tuple[DocumentType, str, str, int]] = [
    (DocumentType.policy, "Quality Policy", "Quality", 24),
    (DocumentType.policy, "WHS Policy", "HSEQ", 24),
    (DocumentType.policy, "Environmental Policy", "HSEQ", 24),
    (DocumentType.procedure, "Document Control Procedure", "Quality", 24),
    (DocumentType.procedure, "Internal Audit Procedure", "Quality", 24),
    (DocumentType.procedure, "Corrective Action Procedure", "Quality", 24),
    (DocumentType.procedure, "Incident Investigation Procedure", "HSEQ", 24),
    (DocumentType.procedure, "Risk Assessment Procedure", "HSEQ", 12),
    (DocumentType.procedure, "Training & Induction Procedure", "HSEQ", 24),
    (DocumentType.procedure, "Supplier Evaluation Procedure", "Procurement", 24),
    (DocumentType.procedure, "Emergency Preparedness & Response Procedure", "HSEQ", 12),
    (DocumentType.procedure, "Asset Inspection & Maintenance Procedure", "Site Operations", 24),
    (DocumentType.procedure, "Field Reporting Procedure", "Site Operations", 24),
    (DocumentType.work_instruction, "Site Induction Work Instruction", "HSEQ", 24),
    (DocumentType.work_instruction, "Working at Heights Work Instruction", "HSEQ", 24),
    (DocumentType.work_instruction, "Excavation Safety Work Instruction", "HSEQ", 24),
    (DocumentType.work_instruction, "PPE Requirements Work Instruction", "HSEQ", 24),
    (DocumentType.form, "Site Safety Inspection Checklist", "HSEQ", 12),
    (DocumentType.form, "Incident Report Form", "HSEQ", 24),
    (DocumentType.form, "Field Daily Report Form", "Site Operations", 24),
    (DocumentType.form, "New Supplier Evaluation Form", "Procurement", 24),
    (DocumentType.register, "Corrective Action Register", "Quality", 12),
    (DocumentType.register, "Risk Register", "HSEQ", 12),
    (DocumentType.register, "Legal & Compliance Obligations Register", "Quality", 12),
]

PROJECT_PERMIT_TITLES = ["Excavation Permit", "Hot Works Permit", "Confined Space Entry Permit",
                          "Traffic Management Plan Approval", "Working at Heights Permit"]


def generate_documents(
    session: Session, rng: random.Random, fake: Faker, company: Company, employees: list[Employee], count: int = 100,
) -> list[Document]:
    quality_hseq_staff = [e for e in employees if e.department in ("Quality", "HSEQ")]

    documents = []
    seq = 1

    def add_document(doc_type: DocumentType, title: str, department: str, review_months: int) -> None:
        nonlocal seq
        # bound so next_review_date stays in the future for baseline (non-planted) documents
        review_days = review_months * 30
        earliest = dt.date.today() - dt.timedelta(days=min(3 * 365, review_days - 14))
        latest = dt.date.today() - dt.timedelta(days=60)
        effective_date = fake.date_between(start_date=min(earliest, latest), end_date=latest)
        next_review = effective_date + dt.timedelta(days=review_days)
        document = Document(
            company_id=company.id,
            document_type=doc_type,
            title=title,
            document_code=f"DOC-{seq:03d}",
            version=f"{rng.randint(1, 4)}.{rng.randint(0, 3)}",
            department=department,
            owner_id=rng.choice(quality_hseq_staff).id if quality_hseq_staff else None,
            effective_date=effective_date,
            review_frequency_months=review_months,
            next_review_date=next_review,
            status=DocumentStatus.current,
        )
        session.add(document)
        documents.append(document)
        seq += 1

    for doc_type, title, department, review_months in DOCUMENT_TEMPLATES:
        add_document(doc_type, title, department, review_months)

    # Fill the remainder with permits/certificates tied to individual projects/assets,
    # to hit the ~100 operational-record target for `documents`.
    while len(documents) < count:
        title = f"{rng.choice(PROJECT_PERMIT_TITLES)} #{seq}"
        add_document(DocumentType.permit, title, "Site Operations", 12)

    session.flush()
    return documents
