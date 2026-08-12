"""Scores the real hybrid retrieval pipeline against eval/datasets/retrieval_qa.yaml.

Run as a CLI: PYTHONPATH=backend backend/.venv/Scripts/python -m eval.retrieval_eval
"""

import pathlib
from collections.abc import Callable
from dataclasses import dataclass

import yaml

QA_DATASET_PATH = pathlib.Path(__file__).parent / "datasets" / "retrieval_qa.yaml"


@dataclass
class QAPair:
    question: str
    expected_document_code: str


@dataclass
class RetrievalEvalResult:
    hit_rate_at_k: float
    mrr: float
    total_questions: int


def load_qa_pairs(path: pathlib.Path = QA_DATASET_PATH) -> list[QAPair]:
    payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    return [QAPair(**entry) for entry in payload["qa_pairs"]]


def evaluate_retrieval(
    qa_pairs: list[QAPair],
    get_ranked_document_codes: Callable[[str], list[str]],
) -> RetrievalEvalResult:
    """Score retrieval quality against a set of known-answer questions.

    Args:
        qa_pairs: the question/expected-document pairs to test.
        get_ranked_document_codes: given a question string, returns the
            ordered list of document_codes retrieval actually returned for
            it (best-first, already limited to whatever k the caller used —
            this function doesn't need to know k itself, it just works with
            whatever list it's handed). In production this wraps the real
            `retrieve(db, question, k=5)` pipeline and pulls out
            `[r.document_code for r in results]`; in tests it's a fake that
            returns canned lists, so these tests don't need a database or the
            real embedding model.

    Returns:
        RetrievalEvalResult with:
          - hit_rate_at_k: fraction of qa_pairs where expected_document_code
            appears ANYWHERE in that question's returned list.
          - mrr: mean reciprocal rank — for each question, 1/rank of the
            expected document's first occurrence in the returned list
            (rank counted from 1, so first place = 1.0, second place = 0.5,
            third = 0.333...); if the expected document doesn't appear at
            all, that question contributes 0 (not skipped — it still
            counts toward the average, it just drags it down). mrr is the
            average of these per-question values across all qa_pairs.
          - total_questions: len(qa_pairs), for context when reporting.

    Example: if a question's expected doc is "PRC-005" and
    get_ranked_document_codes(question) returns
    ["AMG-001", "PRC-005", "WI-002"], that question is a hit (contributes 1
    to hit_rate_at_k's numerator) with reciprocal rank 1/2 = 0.5 (PRC-005 is
    in position 2, using 1-indexed rank).
    """
    total_questions = len(qa_pairs)

    # Avoid division by zero if there are no questions to evaluate.
    if total_questions == 0:
        return RetrievalEvalResult(
            hit_rate_at_k=0.0,
            mrr=0.0,
            total_questions=0,
        )

    # Track how many questions retrieved the expected document
    # and the sum of reciprocal ranks for those documents.
    hit_count = 0
    reciprocal_rank_sum = 0.0

    for qa_pair in qa_pairs:
        ranked_codes = get_ranked_document_codes(qa_pair.question)

        if qa_pair.expected_document_code not in ranked_codes:
            continue  # this question is a miss, contributes 0 to both metrics

        # The expected document was retrieved, so this is a hit.
        hit_count += 1

        # list.index() returns a zero-based position, so add 1
        # to get the 1-based rank used for MRR.
        rank = ranked_codes.index(qa_pair.expected_document_code) + 1

        # The document contributes 1/rank to the MRR numerator.
        # Rank 1 -> 1.0, rank 2 -> 0.5, rank 3 -> 0.333..., etc.
        reciprocal_rank_sum += 1.0 / rank

    # Hit rate is the fraction of questions where the expected
    # document appeared anywhere in the retrieved results.
    hit_rate_at_k = hit_count / total_questions

    # MRR averages the reciprocal rank across ALL questions.
    # Misses have already contributed 0 because they were skipped above.
    mrr = reciprocal_rank_sum / total_questions

    return RetrievalEvalResult(
        hit_rate_at_k=hit_rate_at_k,
        mrr=mrr,
        total_questions=total_questions,
    )

def _real_retrieve_wrapper(db, k: int) -> Callable[[str], list[str]]:
    from app.retrieval.pipeline import retrieve

    def _get_ranked_document_codes(question: str) -> list[str]:
        return [r.document_code for r in retrieve(db, question, k=k)]

    return _get_ranked_document_codes


if __name__ == "__main__":
    from app.db.session import SessionLocal
    from app.retrieval.cache import rebuild_cache

    session = SessionLocal()
    try:
        rebuild_cache(session)
        qa_pairs = load_qa_pairs()
        result = evaluate_retrieval(qa_pairs, _real_retrieve_wrapper(session, k=5))
        print(f"hit_rate@5: {result.hit_rate_at_k:.2%}")
        print(f"MRR:        {result.mrr:.3f}")
        print(f"questions:  {result.total_questions}")
    finally:
        session.close()
