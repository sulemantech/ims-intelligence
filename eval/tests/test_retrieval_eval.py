from eval.retrieval_eval import QAPair, evaluate_retrieval


def test_all_hits_at_rank_one_gives_perfect_scores():
    qa_pairs = [QAPair(question="q1", expected_document_code="A"), QAPair(question="q2", expected_document_code="B")]

    def fake_retrieve(question: str) -> list[str]:
        return {"q1": ["A", "X", "Y"], "q2": ["B", "X", "Y"]}[question]

    result = evaluate_retrieval(qa_pairs, fake_retrieve)
    assert result.hit_rate_at_k == 1.0
    assert result.mrr == 1.0
    assert result.total_questions == 2


def test_complete_miss_gives_zero_scores():
    qa_pairs = [QAPair(question="q1", expected_document_code="A")]

    def fake_retrieve(question: str) -> list[str]:
        return ["X", "Y", "Z"]

    result = evaluate_retrieval(qa_pairs, fake_retrieve)
    assert result.hit_rate_at_k == 0.0
    assert result.mrr == 0.0


def test_hit_at_rank_two_scores_half_reciprocal_rank():
    qa_pairs = [QAPair(question="q1", expected_document_code="A")]

    def fake_retrieve(question: str) -> list[str]:
        return ["X", "A", "Y"]

    result = evaluate_retrieval(qa_pairs, fake_retrieve)
    assert result.hit_rate_at_k == 1.0
    assert result.mrr == 0.5


def test_hit_at_rank_three_scores_one_third_reciprocal_rank():
    qa_pairs = [QAPair(question="q1", expected_document_code="A")]

    def fake_retrieve(question: str) -> list[str]:
        return ["X", "Y", "A"]

    result = evaluate_retrieval(qa_pairs, fake_retrieve)
    assert abs(result.mrr - (1 / 3)) < 1e-9


def test_mixed_hits_and_misses_average_correctly():
    qa_pairs = [
        QAPair(question="hit_rank_1", expected_document_code="A"),
        QAPair(question="hit_rank_2", expected_document_code="B"),
        QAPair(question="miss", expected_document_code="C"),
    ]

    def fake_retrieve(question: str) -> list[str]:
        return {
            "hit_rank_1": ["A", "X"],
            "hit_rank_2": ["X", "B"],
            "miss": ["X", "Y"],
        }[question]

    result = evaluate_retrieval(qa_pairs, fake_retrieve)
    # 2 hits out of 3 questions
    assert abs(result.hit_rate_at_k - (2 / 3)) < 1e-9
    # (1/1 + 1/2 + 0) / 3
    assert abs(result.mrr - ((1 + 0.5 + 0) / 3)) < 1e-9


def test_empty_qa_pairs_does_not_crash():
    result = evaluate_retrieval([], lambda q: ["A", "B"])
    assert result.total_questions == 0
    assert result.hit_rate_at_k == 0.0
    assert result.mrr == 0.0


def test_real_dataset_loads_and_has_expected_shape():
    from eval.retrieval_eval import load_qa_pairs

    qa_pairs = load_qa_pairs()
    assert len(qa_pairs) == 20
    assert all(pair.question and pair.expected_document_code for pair in qa_pairs)
