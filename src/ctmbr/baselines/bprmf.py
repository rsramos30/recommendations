from __future__ import annotations

import random

import numpy as np

from ctmbr.baselines.base import BaseRecommender
from ctmbr.baselines.utils import top_k_recommendations
from ctmbr.training.context import EvaluationQuery, TrainingContext


class BPRMFRecommender(BaseRecommender):
    name = "bprmf"

    def fit(self, train_context: TrainingContext) -> None:
        self.items = train_context.items
        self.users = train_context.users
        self.user_to_idx = train_context.user_to_idx
        self.item_to_idx = train_context.item_to_idx
        self.popularity = train_context.item_popularity.astype(float).to_numpy()

        embedding_dim = int(self.config.get("embedding_dim", 32))
        matrix = train_context.user_item_matrix.toarray().astype(float)
        if matrix.size == 0:
            self.user_factors = np.zeros((len(self.users), embedding_dim), dtype=float)
            self.item_factors = np.zeros((len(self.items), embedding_dim), dtype=float)
        else:
            positives = [(self.user_to_idx[row.user_id], self.item_to_idx[row.item_id]) for row in train_context.interactions.itertuples()]
            self.user_factors = np.random.normal(scale=0.1, size=(len(self.users), embedding_dim))
            self.item_factors = np.random.normal(scale=0.1, size=(len(self.items), embedding_dim))
            learning_rate = float(self.config.get("learning_rate", 0.03))
            epochs = int(self.config.get("epochs", 25))
            weight_decay = float(self.config.get("weight_decay", 1e-4))
            user_positive_items = train_context.interactions.groupby("user_id")["item_id"].apply(set).to_dict()
            losses = []
            for _ in range(epochs):
                random.shuffle(positives)
                batch_losses = []
                for user_idx, pos_item_idx in positives:
                    user_id = self.users[user_idx]
                    negative_item_id = random.choice(self.items)
                    while negative_item_id in user_positive_items[user_id]:
                        negative_item_id = random.choice(self.items)
                    neg_item_idx = self.item_to_idx[negative_item_id]

                    user_vector = self.user_factors[user_idx]
                    pos_vector = self.item_factors[pos_item_idx]
                    neg_vector = self.item_factors[neg_item_idx]
                    margin = float(user_vector @ (pos_vector - neg_vector))
                    sigmoid = 1.0 / (1.0 + np.exp(-margin))
                    gradient = 1.0 - sigmoid

                    user_grad = gradient * (pos_vector - neg_vector) - weight_decay * user_vector
                    pos_grad = gradient * user_vector - weight_decay * pos_vector
                    neg_grad = -gradient * user_vector - weight_decay * neg_vector

                    self.user_factors[user_idx] += learning_rate * user_grad
                    self.item_factors[pos_item_idx] += learning_rate * pos_grad
                    self.item_factors[neg_item_idx] += learning_rate * neg_grad
                    batch_losses.append(-np.log(sigmoid + 1e-8))
                losses.append(float(np.mean(batch_losses)))
            self.artifact.training_curves = {"loss": losses}
        self.artifact.notes.append("NumPy SGD implementation used for BPR-MF.")

    def recommend(self, query: EvaluationQuery, k: int):
        user_idx = self.user_to_idx.get(query.user_id)
        if user_idx is None:
            scores = self.popularity
        else:
            scores = self.user_factors[user_idx] @ self.item_factors.T
        return top_k_recommendations(self.items, np.asarray(scores), k)
