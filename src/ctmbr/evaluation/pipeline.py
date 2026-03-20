from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from ctmbr.evaluation.metrics import (
    calibration_error_at_k,
    catalog_coverage,
    long_tail_recall_at_k,
    ndcg_at_k,
    recall_at_k,
)
from ctmbr.training.context import EvaluationQuery, TrainingContext


@dataclass
class Recommendation:
    item_id: str
    score: float


def rankings_to_frame(partition: str, queries: list[EvaluationQuery], rankings: dict[str, list[Recommendation]]) -> pd.DataFrame:
    rows = []
    for query in queries:
        for rank, recommendation in enumerate(rankings.get(query.query_id, []), start=1):
            rows.append(
                {
                    "query_id": query.query_id,
                    "user_id": query.user_id,
                    "partition": partition,
                    "rank": rank,
                    "item_id": recommendation.item_id,
                    "score": recommendation.score,
                }
            )
    return pd.DataFrame(rows)


def evaluate_rankings(
    train_context: TrainingContext,
    queries: list[EvaluationQuery],
    rankings: dict[str, list[Recommendation]],
    k: int,
) -> dict[str, float]:
    prediction_map = {query_id: [rec.item_id for rec in recs] for query_id, recs in rankings.items()}
    recall_scores = [recall_at_k(prediction_map.get(query.query_id, []), query.target_item_ids, k) for query in queries]
    ndcg_scores = [ndcg_at_k(prediction_map.get(query.query_id, []), query.target_item_ids, k) for query in queries]

    item_to_category = (
        train_context.item_metadata["category"]
        .fillna("")
        .astype(str)
        .to_dict()
    )

    return {
        f"recall@{k}": float(sum(recall_scores) / len(recall_scores)) if recall_scores else 0.0,
        f"ndcg@{k}": float(sum(ndcg_scores) / len(ndcg_scores)) if ndcg_scores else 0.0,
        "catalog_coverage": catalog_coverage(prediction_map, catalog_size=len(train_context.items), k=k),
        f"long_tail_recall@{k}": long_tail_recall_at_k(prediction_map, queries, train_context, k=k),
        "calibration_error": calibration_error_at_k(prediction_map, queries, item_to_category, k=k),
    }
