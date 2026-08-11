"""Thin wrapper around a local sentence-transformers embedding model.

Loading the model is the expensive part (reads weights from disk/cache into
memory), so it's cached process-wide via lru_cache — every caller gets the
same loaded model instead of re-loading it per request.
"""

from functools import lru_cache

from sentence_transformers import SentenceTransformer

from app.core.config import get_settings


@lru_cache
def get_embedding_model() -> SentenceTransformer:
    settings = get_settings()
    return SentenceTransformer(settings.embedding_model_name)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a batch of texts. Returns one 384-dim vector per input text,
    in the same order. Used both for embedding chunks at ingest time and
    for embedding the user's query at retrieval time — same model either
    way, since a query and a chunk need to land in the same vector space
    to be comparable.
    """
    if not texts:
        return []
    model = get_embedding_model()
    vectors = model.encode(texts, normalize_embeddings=True)
    return vectors.tolist()


def embed_text(text: str) -> list[float]:
    return embed_texts([text])[0]
