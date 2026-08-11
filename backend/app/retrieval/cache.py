"""Process-wide, in-memory retrieval cache: the BM25 index (which can't live
in Postgres the way the vector index does) plus a chunk_id -> metadata
lookup used to turn fused/reranked chunk IDs back into citable content.
Rebuilt from the DB on FastAPI startup and after every ingestion run.
"""

from dataclasses import dataclass
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.kb import KBChunk, KBDocument
from app.retrieval.bm25_index import BM25Index, build_bm25_index


@dataclass
class ChunkMeta:
    content: str
    document_code: str
    title: str
    section_heading: str | None
    version: str
    effective_date: dt.date | None


_bm25_index: BM25Index | None = None
_chunk_lookup: dict[str, ChunkMeta] = {}


def rebuild_cache(db: Session) -> None:
    global _bm25_index, _chunk_lookup

    rows = db.execute(
        select(KBChunk, KBDocument)
        .join(KBDocument, KBChunk.kb_document_id == KBDocument.id)
    ).all()

    chunk_lookup: dict[str, ChunkMeta] = {}
    bm25_source: list[tuple[str, str]] = []
    for chunk, document in rows:
        chunk_id = str(chunk.id)
        chunk_lookup[chunk_id] = ChunkMeta(
            content=chunk.content,
            document_code=document.document_code,
            title=document.title,
            section_heading=chunk.section_heading,
            version=document.version,
            effective_date=document.effective_date,
        )
        bm25_source.append((chunk_id, chunk.content))

    _chunk_lookup = chunk_lookup
    _bm25_index = build_bm25_index(bm25_source)


def get_bm25_index() -> BM25Index:
    if _bm25_index is None:
        raise RuntimeError("Retrieval cache not built yet — call rebuild_cache() first")
    return _bm25_index


def get_chunk_lookup() -> dict[str, ChunkMeta]:
    return _chunk_lookup
