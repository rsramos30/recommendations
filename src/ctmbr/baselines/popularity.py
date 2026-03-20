from __future__ import annotations

import numpy as np

from ctmbr.baselines.base import BaseRecommender
from ctmbr.baselines.utils import top_k_recommendations
from ctmbr.training.context import EvaluationQuery, TrainingContext


class PopularityRecommender(BaseRecommender):
    name = "popularity"

    def fit(self, train_context: TrainingContext) -> None:
        counts = train_context.item_popularity.astype(float).to_numpy()
        denominator = counts.sum() or 1.0
        self.scores = counts / denominator
        self.items = train_context.items

    def recommend(self, query: EvaluationQuery, k: int):
        return top_k_recommendations(self.items, self.scores, k)
