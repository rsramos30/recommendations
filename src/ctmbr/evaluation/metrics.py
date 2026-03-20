from __future__ import annotations

import math
from collections import Counter

import numpy as np

from ctmbr.training.context import EvaluationQuery, TrainingContext


def recall_at_k(predictions: list[str], targets: list[str], k: int) -> float:
    if not targets:
        return 0.0
    predicted = set(predictions[:k])
    target_set = set(targets)
    return len(predicted & target_set) / len(target_set)


def ndcg_at_k(predictions: list[str], targets: list[str], k: int) -> float:
    target_set = set(targets)
    if not target_set:
        return 0.0
    dcg = 0.0
    for index, item_id in enumerate(predictions[:k], start=1):
        if item_id in target_set:
            dcg += 1.0 / math.log2(index + 1)
    ideal_hits = min(len(target_set), k)
    idcg = sum(1.0 / math.log2(index + 1) for index in range(1, ideal_hits + 1))
    return dcg / idcg if idcg else 0.0


def catalog_coverage(rankings: dict[str, list[str]], catalog_size: int, k: int) -> float:
    if catalog_size == 0:
        return 0.0
    covered = {item_id for items in rankings.values() for item_id in items[:k]}
    return len(covered) / catalog_size


def long_tail_recall_at_k(
    rankings: dict[str, list[str]],
    queries: list[EvaluationQuery],
    train_context: TrainingContext,
    k: int,
    tail_fraction: float = 0.8,
) -> float:
    popularity = train_context.item_popularity.sort_values(ascending=True)
    tail_size = max(1, int(len(popularity) * tail_fraction))
    tail_items = set(popularity.iloc[:tail_size].index.tolist())

    hits = 0
    total = 0
    for query in queries:
        tail_targets = [item_id for item_id in query.target_item_ids if item_id in tail_items]
        if not tail_targets:
            continue
        hits += len(set(rankings.get(query.query_id, [])[:k]) & set(tail_targets))
        total += len(set(tail_targets))
    return hits / total if total else 0.0


def _distribution_from_items(items: list[str], item_to_category: dict[str, str]) -> dict[str, float]:
    categories = [item_to_category[item_id] for item_id in items if item_id in item_to_category and item_to_category[item_id]]
    if not categories:
        return {}
    counter = Counter(categories)
    total = sum(counter.values())
    return {category: count / total for category, count in counter.items()}


def _jensen_shannon_divergence(left: dict[str, float], right: dict[str, float]) -> float:
    support = sorted(set(left) | set(right))
    if not support:
        return 0.0
    p = np.array([left.get(key, 0.0) for key in support], dtype=float)
    q = np.array([right.get(key, 0.0) for key in support], dtype=float)
    m = 0.5 * (p + q)

    def _kl(a: np.ndarray, b: np.ndarray) -> float:
        mask = a > 0
        return float(np.sum(a[mask] * np.log2(a[mask] / b[mask])))

    return 0.5 * _kl(p, m) + 0.5 * _kl(q, m)


def calibration_error_at_k(
    rankings: dict[str, list[str]],
    queries: list[EvaluationQuery],
    item_to_category: dict[str, str],
    k: int,
) -> float:
    distances = []
    for query in queries:
        history_distribution = _distribution_from_items(query.history_item_ids, item_to_category)
        recommendation_distribution = _distribution_from_items(rankings.get(query.query_id, [])[:k], item_to_category)
        if history_distribution and recommendation_distribution:
            distances.append(_jensen_shannon_divergence(history_distribution, recommendation_distribution))
    return float(np.mean(distances)) if distances else 0.0
