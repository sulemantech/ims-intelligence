"""Reciprocal Rank Fusion — merges multiple ranked result lists (e.g. a semantic
search ranking and a BM25 keyword-search ranking) into one combined ranking,
using each item's rank position rather than its raw score (which isn't
comparable across different retrieval methods).

Reference: Cormack, Clarke & Buettcher (2009), "Reciprocal Rank Fusion
Outperforms Condorcet and Individual Rank Learning Methods".
"""


def reciprocal_rank_fusion(
    ranked_lists: list[list[str]],
    k: int = 60,
) -> list[tuple[str, float]]:
    """Fuse multiple rankings of the same item type into one.

    Args:
        ranked_lists: one list per retrieval method, each a sequence of item
            IDs already sorted best-first (rank 0 = best). E.g.:
                semantic_ranked = ["chunk_9", "chunk_2", "chunk_5"]
                bm25_ranked     = ["chunk_2", "chunk_9", "chunk_11"]
        k: smoothing constant (standard default: 60). Larger k flattens the
            gap between rank #1 and rank #2; smaller k rewards top ranks
            more aggressively.

    Returns:
        A list of (item_id, fused_score) tuples, sorted by fused_score
        descending (best first). Every item that appears in at least one
        input list appears exactly once in the output — an item missing
        from a list simply doesn't get that list's term added to its score.

    Example:
        >>> reciprocal_rank_fusion([["a", "b", "c"], ["b", "a", "d"]], k=60)
        [('a', 0.032...), ('b', 0.032...), ('c', 0.016...), ('d', 0.016...)]
        # 'a' and 'b' each appear in both lists (near the top), so they
        # out-rank 'c' and 'd', which each appear in only one list.
    """
    dict_scores: dict[str, float] = {}
    for ranked_list in ranked_lists:
        for rank, item_id in enumerate(ranked_list):
            dict_scores[item_id] = dict_scores.get(item_id, 0) + 1 / (k + rank)
    return sorted(dict_scores.items(), key=lambda x: x[1], reverse=True)
