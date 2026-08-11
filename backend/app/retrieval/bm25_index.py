"""In-process BM25 keyword index over the knowledge base chunks.

The corpus is small (a few hundred chunks at most), so there's no need for a
real search engine (Elasticsearch/OpenSearch) — an in-memory index rebuilt
on backend startup and after each ingestion run is simpler and sufficient.
"""

import re
from dataclasses import dataclass

from rank_bm25 import BM25Okapi

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def _tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


@dataclass
class BM25Index:
    chunk_ids: list[str]
    _bm25: BM25Okapi

    def query(self, query_text: str, top_n: int = 20) -> list[str]:
        """Return up to `top_n` chunk IDs ranked best-first by BM25 score."""
        if not self.chunk_ids:
            return []
        scores = self._bm25.get_scores(_tokenize(query_text))
        ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        return [self.chunk_ids[i] for i in ranked[:top_n] if scores[i] > 0]


def build_bm25_index(chunks: list[tuple[str, str]]) -> BM25Index:
    """Build an index from (chunk_id, chunk_text) pairs."""
    chunk_ids = [chunk_id for chunk_id, _ in chunks]
    tokenized_corpus = [_tokenize(text) for _, text in chunks]
    bm25 = BM25Okapi(tokenized_corpus) if tokenized_corpus else BM25Okapi([[""]])
    return BM25Index(chunk_ids=chunk_ids, _bm25=bm25)
