from __future__ import annotations

import random

import numpy as np
from scipy import sparse

from ctmbr.baselines.base import BaseRecommender
from ctmbr.baselines.utils import top_k_recommendations
from ctmbr.training.context import EvaluationQuery, TrainingContext

class LightGCNRecommender(BaseRecommender):
    name = "lightgcn"

    def fit(self, train_context: TrainingContext) -> None:
        self.items = train_context.items
        self.users = train_context.users
        self.user_to_idx = train_context.user_to_idx
        self.item_to_idx = train_context.item_to_idx
        self.popularity = train_context.item_popularity.astype(float).to_numpy()

        embedding_dim = int(self.config.get("embedding_dim", 32))
        layers = int(self.config.get("layers", 2))

        interaction_matrix = train_context.user_item_matrix.copy().astype(np.float32)
        interaction_matrix.data = np.ones_like(interaction_matrix.data)
        adjacency = sparse.bmat(
            [
                [None, interaction_matrix],
                [interaction_matrix.T, None],
            ],
            format="csr",
        )
        degree = np.asarray(adjacency.sum(axis=1)).ravel()
        degree[degree == 0.0] = 1.0
        inverse_sqrt = sparse.diags(np.power(degree, -0.5))
        normalized_adjacency = inverse_sqrt @ adjacency @ inverse_sqrt
        matrix = interaction_matrix.toarray()
        if matrix.size == 0:
            user_factors = np.zeros((len(self.users), embedding_dim), dtype=float)
            item_factors = np.zeros((len(self.items), embedding_dim), dtype=float)
        else:
            left, singular_values, right = np.linalg.svd(matrix, full_matrices=False)
            rank = min(embedding_dim, len(singular_values))
            scaling = np.sqrt(singular_values[:rank])
            user_factors = left[:, :rank] * scaling
            item_factors = right[:rank, :].T * scaling
        combined = np.vstack([user_factors, item_factors])
        representations = [combined]
        current = combined
        for _ in range(layers):
            current = normalized_adjacency @ current
            representations.append(current)
        stacked = np.mean(representations, axis=0)
        self.final_user_embeddings = stacked[: len(self.users)]
        self.final_item_embeddings = stacked[len(self.users) :]
        self.artifact.training_curves = {"layers": [float(layers)]}
        self.artifact.notes.append("Spectral LightGCN approximation used.")

    def recommend(self, query: EvaluationQuery, k: int):
        user_idx = self.user_to_idx.get(query.user_id)
        if user_idx is None:
            scores = self.popularity
        else:
            scores = self.final_user_embeddings[user_idx] @ self.final_item_embeddings.T
        return top_k_recommendations(self.items, np.asarray(scores), k)
