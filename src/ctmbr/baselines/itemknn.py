from __future__ import annotations

import numpy as np
from scipy import sparse

from ctmbr.baselines.base import BaseRecommender
from ctmbr.baselines.utils import top_k_recommendations
from ctmbr.training.context import EvaluationQuery, TrainingContext


class ItemKNNRecommender(BaseRecommender):
    name = "itemknn"

    def fit(self, train_context: TrainingContext) -> None:
        basket_ids = sorted(train_context.train_baskets["basket_id"].astype(str).unique().tolist())
        basket_to_idx = {basket_id: index for index, basket_id in enumerate(basket_ids)}
        basket_item = train_context.interactions[["basket_id", "item_id"]].drop_duplicates()
        matrix = sparse.coo_matrix(
            (
                np.ones(len(basket_item), dtype=float),
                (
                    basket_item["basket_id"].map(basket_to_idx),
                    basket_item["item_id"].map(train_context.item_to_idx),
                ),
            ),
            shape=(len(basket_ids), len(train_context.items)),
        ).tocsr()

        item_frequency = np.asarray(matrix.sum(axis=0)).ravel()
        cooccurrence = (matrix.T @ matrix).tocsr().astype(float)
        cooccurrence.setdiag(0.0)
        scale = np.sqrt(np.outer(item_frequency, item_frequency))
        scale[scale == 0.0] = 1.0
        similarity = cooccurrence.toarray() / scale
        np.fill_diagonal(similarity, 0.0)

        self.items = train_context.items
        self.item_to_idx = train_context.item_to_idx
        self.similarity = similarity
        self.default_scores = train_context.item_popularity.astype(float).to_numpy()

    def recommend(self, query: EvaluationQuery, k: int):
        history_indices = [self.item_to_idx[item_id] for item_id in query.history_item_ids if item_id in self.item_to_idx]
        if not history_indices:
            scores = self.default_scores
        else:
            scores = self.similarity[history_indices].sum(axis=0)
            scores = np.asarray(scores).ravel() + (self.default_scores * 0.05)
        return top_k_recommendations(self.items, scores, k)
