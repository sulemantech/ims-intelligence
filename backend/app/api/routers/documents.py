from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.document import Document
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.document import DocumentOut

router = APIRouter(prefix="/api", tags=["documents"])


@router.get("/documents", response_model=list[DocumentOut])
def list_documents(
    document_type: str | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Document]:
    stmt = select(Document).where(Document.company_id == user.company_id)
    if document_type is not None:
        stmt = stmt.where(Document.document_type == document_type)
    if status is not None:
        stmt = stmt.where(Document.status == status)
    return list(db.scalars(stmt))
