import datetime as dt

from pgvector.sqlalchemy import Vector
from sqlalchemy import BigInteger, Date, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.enums import DocumentType
from app.db.models.mixins import IdMixin, TimestampMixin
from app.db.session import Base

EMBEDDING_DIM = 384


class KBDocument(IdMixin, TimestampMixin, Base):
    __tablename__ = "kb_documents"

    document_code: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    document_type: Mapped[DocumentType] = mapped_column(Enum(DocumentType, name="kb_document_type"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    version: Mapped[str] = mapped_column(String(16), nullable=False)
    department: Mapped[str | None] = mapped_column(String(120))
    effective_date: Mapped[dt.date | None] = mapped_column(Date)
    source_path: Mapped[str] = mapped_column(String(500), nullable=False)

    chunks: Mapped[list["KBChunk"]] = relationship(back_populates="document", cascade="all, delete-orphan")


class KBChunk(IdMixin, Base):
    __tablename__ = "kb_chunks"

    kb_document_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("kb_documents.id"), nullable=False, index=True)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    section_heading: Mapped[str | None] = mapped_column(String(255))
    content: Mapped[str] = mapped_column(Text, nullable=False)
    token_count: Mapped[int | None] = mapped_column(Integer)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(EMBEDDING_DIM))

    document: Mapped["KBDocument"] = relationship(back_populates="chunks")
