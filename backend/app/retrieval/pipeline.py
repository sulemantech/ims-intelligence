"""The full hybrid retrieval pipeline:

    query
      +-> pgvector cosine search (top 20)  --+
      +-> BM25 keyword search (top 20)     --+--> RRF fuse --> top 20 --> cross-encoder rerank --> top k

Each stage's module has its own reasoning documented alongside it
(embeddings.py, bm25_index.py, hybrid_search.py, reranker.py) — this module
just wires them together in order.
"""

import datetime as dt
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.kb import KBChunk
from app.retrieval.cache import get_bm25_index, get_chunk_lookup
from app.retrieval.embeddings import embed_text
from app.retrieval.hybrid_search import reciprocal_rank_fusion
from app.retrieval.reranker import rerank


@dataclass
class RetrievedChunk:
    chunk_id: int
    document_code: str
    title: str
    section_heading: str | None
    version: str
    effective_date: dt.date | None
    content: str
    score: float


def retrieve(
    db: Session,
    query: str,
    k: int = 5,
    semantic_top_n: int = 20,
    bm25_top_n: int = 20,
    rrf_candidates: int = 20,
) -> list[RetrievedChunk]:
    query_vector = embed_text(query)

    semantic_ranked = [
        str(chunk_id)
        for chunk_id in db.execute(
            select(KBChunk.id)
            .order_by(KBChunk.embedding.cosine_distance(query_vector))
            .limit(semantic_top_n)
        ).scalars()
    ]

    bm25_ranked = get_bm25_index().query(query, top_n=bm25_top_n)

    fused = reciprocal_rank_fusion([semantic_ranked, bm25_ranked])
    candidate_ids = [chunk_id for chunk_id, _ in fused[:rrf_candidates]]

    chunk_lookup = get_chunk_lookup()
    candidates = [(cid, chunk_lookup[cid].content) for cid in candidate_ids if cid in chunk_lookup]

    reranked = rerank(query, candidates)

    results = []
    for chunk_id, score in reranked[:k]:
        meta = chunk_lookup[chunk_id]
        results.append(
            RetrievedChunk(
                chunk_id=int(chunk_id),
                document_code=meta.document_code,
                title=meta.title,
                section_heading=meta.section_heading,
                version=meta.version,
                effective_date=meta.effective_date,
                content=meta.content,
                score=score,
            )
        )
    return results
