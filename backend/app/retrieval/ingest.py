"""Knowledge base ingestion: walks data/knowledge_base/**/*.md, parses each
document's frontmatter + body, chunks and embeds it, and stores the result
in kb_documents/kb_chunks. Rerunning this (e.g. after editing a document) is
safe — documents are upserted by document_code and their old chunks are
replaced, not duplicated.

Run as a CLI: PYTHONPATH=backend backend/.venv/Scripts/python -m app.retrieval.ingest
"""

import datetime as dt
import pathlib
from dataclasses import dataclass

import yaml
from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models.kb import KBChunk, KBDocument
from app.db.session import SessionLocal
from app.retrieval.cache import rebuild_cache
from app.retrieval.chunking import Chunk, chunk_document
from app.retrieval.embeddings import embed_texts


@dataclass
class ParsedDocument:
    document_code: str
    document_type: str
    title: str
    version: str
    department: str
    effective_date: dt.date
    source_path: str
    body: str


@dataclass
class IngestSummary:
    documents: int
    chunks: int


def parse_document(path: pathlib.Path) -> ParsedDocument:
    """Parse one knowledge-base markdown file into frontmatter fields + body.

    File format (all 48 files under data/knowledge_base/ follow this):

        ---
        document_code: POL-001
        document_type: policy
        title: Quality Policy
        version: "3.0"
        department: Quality
        effective_date: 2025-02-01
        review_frequency_months: 24
        ---

        ## Purpose
        ...markdown body...

    Steps:
      1. Read the file's text.
      2. Split it into the YAML frontmatter block and the body. The file
         starts with a line that is exactly "---", the frontmatter YAML
         runs until the next line that is exactly "---", and everything
         after that second "---" is the body.
         Hint: `text.split("---", 2)` on a string starting with "---" gives
         you `["", yaml_text, body_text]` — the empty first element is the
         (nothing) before the first "---".
      3. Parse the YAML block with `yaml.safe_load(yaml_text)` — it returns
         a dict with the frontmatter fields. Note `effective_date` in the
         YAML (e.g. `2025-02-01`) is automatically parsed by PyYAML into a
         real `datetime.date` object already — no manual date parsing
         needed.
      4. Build and return a ParsedDocument. `source_path` should be the
         file path as a string (`str(path)`), so kb_documents.source_path
         records where each document came from. `body` should be `.strip()`-ed.
         `review_frequency_months` from the YAML is intentionally NOT part
         of ParsedDocument — KBDocument (unlike the operational `documents`
         table) doesn't track a review cycle, so that field is just ignored.
    """
    text = path.read_text(encoding="utf-8")
    _, yaml_text, body_text = text.split("---", 2)
    frontmatter = yaml.safe_load(yaml_text)
    return ParsedDocument(document_code=frontmatter["document_code"], 
                          document_type=frontmatter["document_type"],
                          title=frontmatter["title"], 
                          version=frontmatter["version"], 
                          department=frontmatter["department"], 
                          effective_date=frontmatter["effective_date"], 
                          source_path=str(path),body=body_text.strip() if body_text else None )
    

def ingest_all(
    db: Session,
    kb_dir: pathlib.Path,
    chunk_fn=chunk_document,
    embed_fn=embed_texts,
) -> IngestSummary:
    """Ingest every .md file under kb_dir into kb_documents/kb_chunks.

    Args:
        db: an active SQLAlchemy session.
        kb_dir: directory to walk recursively for *.md files
            (`kb_dir.rglob("*.md")` finds them regardless of subfolder).
        chunk_fn: defaults to your real chunk_document; tests may swap it.
        embed_fn: defaults to the real embed_texts (loads the actual
            model); tests pass a fast fake here instead, since loading the
            real sentence-transformers model in every test run would be
            slow — that's the whole reason this is a parameter rather than
            a hardcoded import inside the function body.

    Steps, per file:
      1. `parsed = parse_document(path)`.
      2. Upsert the KBDocument: query for an existing row by
         `document_code == parsed.document_code`
         (`db.scalar(select(KBDocument).where(...))`). If found, update its
         fields in place; if not, construct a new `KBDocument(...)` and
         `db.add(...)` it. Either way you need its `.id` next, so
         `db.flush()` after adding a new one (flush assigns the auto-
         generated primary key without fully committing the transaction).
      3. Delete this document's existing chunks before re-adding new ones —
         otherwise re-running ingestion on an edited file would leave stale
         chunks behind alongside the new ones. `db.execute(delete(KBChunk).where(KBChunk.kb_document_id == kb_document.id))`
         works (import `delete` from sqlalchemy).
      4. `chunks = chunk_fn(parsed.body)` — a list of your `Chunk` objects.
      5. Embed all of this document's chunks in **one batch call**, not one
         call per chunk: `vectors = embed_fn([c.content for c in chunks])`.
      6. For each `(chunk, vector)` pair (`zip(chunks, vectors)`), construct
         a `KBChunk(kb_document_id=..., chunk_index=..., section_heading=...,
         content=..., token_count=..., embedding=...)` and `db.add(...)` it.

    After the loop over all files:
      - `db.commit()` once, at the end (not per-file — one transaction for
        the whole ingestion run is simpler and means a failure partway
        doesn't leave a half-updated knowledge base).
      - Call `rebuild_cache(db)` so the in-memory BM25 index and chunk
        lookup reflect what was just ingested — without this, retrieval
        would keep using stale/empty cache data until the process restarts.
      - Return `IngestSummary(documents=<count>, chunks=<total chunk count>)`.
    """
    doc_count = 0
    chunk_count = 0
    for path in kb_dir.rglob("*.md"):
        parsed = parse_document(path)
        kb_document = db.scalar(select(KBDocument).where(KBDocument.document_code == parsed.document_code))
        if kb_document:
            kb_document.document_type = parsed.document_type
            kb_document.title = parsed.title
            kb_document.version = parsed.version
            kb_document.department = parsed.department
            kb_document.effective_date = parsed.effective_date
            kb_document.source_path = parsed.source_path
        else:
            kb_document = KBDocument(
                document_code=parsed.document_code,
                document_type=parsed.document_type,
                title=parsed.title,
                version=parsed.version,
                department=parsed.department,
                effective_date=parsed.effective_date,
                source_path=parsed.source_path,
            )
            db.add(kb_document)
            db.flush()  # assign id to new document

        db.execute(delete(KBChunk).where(KBChunk.kb_document_id == kb_document.id))
        chunks = chunk_fn(parsed.body)
        vectors = embed_fn([c.content for c in chunks])
        for i, (chunk, vector) in enumerate(zip(chunks, vectors)):
            db.add(KBChunk(
                kb_document_id=kb_document.id,
                chunk_index=i,
                section_heading=chunk.section_heading,
                content=chunk.content,
                token_count=chunk.token_count,
                embedding=vector,
            ))
        doc_count += 1
        chunk_count += len(chunks)
    db.commit()
    rebuild_cache(db)
    return IngestSummary(documents=doc_count, chunks=chunk_count)
    

if __name__ == "__main__":
    settings = get_settings()
    session = SessionLocal()
    try:
        summary = ingest_all(session, pathlib.Path(settings.kb_documents_dir))
        print(f"Ingested {summary.documents} documents, {summary.chunks} chunks.")
    finally:
        session.close()
