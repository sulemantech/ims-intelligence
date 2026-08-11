"""Cross-encoder reranking — the final, most accurate (and most expensive)
step of the retrieval pipeline, applied only to the small candidate set that
survives RRF fusion.
"""

from functools import lru_cache

from sentence_transformers import CrossEncoder

from app.core.config import get_settings


@lru_cache
def get_reranker_model() -> CrossEncoder:
    settings = get_settings()
    return CrossEncoder(settings.reranker_model_name)


def rerank(query: str, candidates: list[tuple[str, str]]) -> list[tuple[str, float]]:
    """Rerank candidates against the query.

    Args:
        query: the user's query text.
        candidates: (chunk_id, chunk_text) pairs, in any order.

    Returns:
        (chunk_id, relevance_score) pairs, sorted best-first.
    """
    if not candidates:
        return []

    model = get_reranker_model()
    pairs = [(query, text) for _, text in candidates]
    scores = model.predict(pairs)

    scored = [(chunk_id, float(score)) for (chunk_id, _), score in zip(candidates, scores)]
    return sorted(scored, key=lambda item: item[1], reverse=True)
