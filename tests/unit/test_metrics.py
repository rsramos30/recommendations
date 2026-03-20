from ctmbr.evaluation.metrics import calibration_error_at_k, ndcg_at_k, recall_at_k
from ctmbr.training.context import EvaluationQuery


def test_recall_at_k_matches_expected_hits():
    predictions = ["a", "b", "c"]
    targets = ["b", "d"]
    assert recall_at_k(predictions, targets, 3) == 0.5


def test_ndcg_at_k_rewards_earlier_relevant_items():
    better = ndcg_at_k(["b", "x", "d"], ["b", "d"], 3)
    worse = ndcg_at_k(["x", "b", "d"], ["b", "d"], 3)
    assert better > worse


def test_calibration_error_is_zero_for_matching_distributions():
    item_to_category = {"i1": "tops", "i2": "tops", "i3": "shoes", "i4": "shoes"}
    queries = [
        EvaluationQuery(
            query_id="q1",
            user_id="u1",
            partition="test",
            history_basket_ids=["b1"],
            history_item_ids=["i1", "i3"],
            target_item_ids=["i2"],
        )
    ]
    rankings = {"q1": ["i2", "i4"]}
    assert calibration_error_at_k(rankings, queries, item_to_category, 2) == 0.0
