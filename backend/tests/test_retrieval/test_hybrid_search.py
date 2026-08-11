from app.retrieval.hybrid_search import reciprocal_rank_fusion


def test_item_in_both_lists_beats_item_in_only_one():
    semantic = ["a", "b", "c"]
    bm25 = ["b", "a", "d"]
    fused = reciprocal_rank_fusion([semantic, bm25], k=60)
    fused_ids = [item_id for item_id, _ in fused]

    # 'a' and 'b' each appear near the top of both lists -> should outrank
    # 'c' and 'd', which each appear in only one list.
    assert set(fused_ids[:2]) == {"a", "b"}
    assert set(fused_ids[2:]) == {"c", "d"}


def test_results_are_sorted_descending_by_score():
    fused = reciprocal_rank_fusion([["x", "y", "z"]], k=60)
    scores = [score for _, score in fused]
    assert scores == sorted(scores, reverse=True)


def test_rank_zero_scores_higher_than_lower_ranks_in_same_list():
    fused = dict(reciprocal_rank_fusion([["first", "second", "third"]], k=60))
    assert fused["first"] > fused["second"] > fused["third"]


def test_every_item_appears_exactly_once_even_if_in_multiple_lists():
    fused = reciprocal_rank_fusion([["a", "b"], ["b", "a"], ["a", "c"]], k=60)
    ids = [item_id for item_id, _ in fused]
    assert sorted(ids) == ["a", "b", "c"]
    assert len(ids) == len(set(ids))


def test_empty_input_returns_empty_list():
    assert reciprocal_rank_fusion([], k=60) == []
    assert reciprocal_rank_fusion([[]], k=60) == []


def test_matches_hand_computed_scores():
    # single list, rank 0 and rank 1 -> score = 1/(k+0) and 1/(k+1)
    fused = dict(reciprocal_rank_fusion([["only_item", "second_item"]], k=60))
    assert fused["only_item"] == 1 / 60
    assert fused["second_item"] == 1 / 61


def test_higher_k_flattens_the_score_gap_between_ranks():
    low_k = dict(reciprocal_rank_fusion([["a", "b"]], k=1))
    high_k = dict(reciprocal_rank_fusion([["a", "b"]], k=1000))

    gap_low_k = low_k["a"] - low_k["b"]
    gap_high_k = high_k["a"] - high_k["b"]
    assert gap_low_k > gap_high_k
