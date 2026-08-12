import datetime as dt
import pathlib

import pytest
from sqlalchemy import delete, select

from app.db.models.kb import KBChunk, KBDocument
from app.retrieval.ingest import ingest_all, parse_document

SAMPLE_DOC = """---
document_code: TEST-001
document_type: policy
title: Test Policy
version: "1.0"
department: Quality
effective_date: 2025-01-15
review_frequency_months: 24
---

## Purpose
This is a short test document used only by the ingest test suite.

## Scope
It applies to nothing real.
"""


def _fake_embed(texts: list[str]) -> list[list[float]]:
    """Fast fake embedder for tests — avoids loading the real ~90MB model.
    Returns a distinct-but-deterministic 384-dim vector per text (must match
    kb_chunks.embedding's fixed Vector(384) column — pgvector enforces the
    dimension at insert time, even though these tests don't do vector search
    and don't care what the values actually are).
    """
    return [[float(len(t)), *([0.0] * 383)] for t in texts]


@pytest.fixture()
def cleanup_test_kb_rows(db_session):
    yield
    # ingest_all commits internally, so the db_session rollback in conftest
    # won't undo it — clean up explicitly by document_code prefix.
    doc = db_session.scalar(select(KBDocument).where(KBDocument.document_code == "TEST-001"))
    if doc:
        db_session.execute(delete(KBChunk).where(KBChunk.kb_document_id == doc.id))
        db_session.execute(delete(KBDocument).where(KBDocument.id == doc.id))
        db_session.commit()


def test_parse_document_extracts_frontmatter_and_body(tmp_path):
    file_path = tmp_path / "TEST-001-test-policy.md"
    file_path.write_text(SAMPLE_DOC, encoding="utf-8")

    parsed = parse_document(file_path)

    assert parsed.document_code == "TEST-001"
    assert parsed.document_type == "policy"
    assert parsed.title == "Test Policy"
    assert parsed.version == "1.0"
    assert parsed.department == "Quality"
    assert parsed.effective_date == dt.date(2025, 1, 15)
    assert parsed.source_path == str(file_path)


def test_parse_document_body_contains_only_markdown_content(tmp_path):
    file_path = tmp_path / "TEST-001-test-policy.md"
    file_path.write_text(SAMPLE_DOC, encoding="utf-8")

    parsed = parse_document(file_path)

    assert "document_code" not in parsed.body  # frontmatter must not leak into body
    assert parsed.body.startswith("## Purpose")
    assert "## Scope" in parsed.body


def test_ingest_all_creates_document_and_chunks(tmp_path, db_session, cleanup_test_kb_rows):
    kb_dir = tmp_path / "kb"
    kb_dir.mkdir()
    (kb_dir / "TEST-001-test-policy.md").write_text(SAMPLE_DOC, encoding="utf-8")

    summary = ingest_all(db_session, kb_dir, embed_fn=_fake_embed)

    assert summary.documents == 1
    assert summary.chunks == 2  # "Purpose" and "Scope" sections

    doc = db_session.scalar(select(KBDocument).where(KBDocument.document_code == "TEST-001"))
    assert doc is not None
    assert doc.title == "Test Policy"

    chunks = db_session.scalars(select(KBChunk).where(KBChunk.kb_document_id == doc.id)).all()
    assert len(chunks) == 2
    assert {c.section_heading for c in chunks} == {"Purpose", "Scope"}
    assert all(c.embedding is not None for c in chunks)


def test_ingest_all_is_idempotent_on_rerun(tmp_path, db_session, cleanup_test_kb_rows):
    kb_dir = tmp_path / "kb"
    kb_dir.mkdir()
    (kb_dir / "TEST-001-test-policy.md").write_text(SAMPLE_DOC, encoding="utf-8")

    ingest_all(db_session, kb_dir, embed_fn=_fake_embed)
    ingest_all(db_session, kb_dir, embed_fn=_fake_embed)  # run again, unchanged file

    docs = db_session.scalars(select(KBDocument).where(KBDocument.document_code == "TEST-001")).all()
    assert len(docs) == 1  # upserted, not duplicated

    chunks = db_session.scalars(select(KBChunk).where(KBChunk.kb_document_id == docs[0].id)).all()
    assert len(chunks) == 2  # old chunks replaced, not doubled to 4
