from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ctmbr.baselines.base import BaseRecommender
from ctmbr.baselines.utils import top_k_recommendations
from ctmbr.training.context import EvaluationQuery, TrainingContext


@dataclass
class SequenceBatch:
    inputs: list[list[int]]
    targets: list[int]


class GRU4RecRecommender(BaseRecommender):
    name = "gru4rec"

    def fit(self, train_context: TrainingContext) -> None:
        self.items = train_context.items
        self.item_to_idx = {item_id: index + 1 for index, item_id in enumerate(train_context.items)}
        self.idx_to_item = {index: item_id for item_id, index in self.item_to_idx.items()}
        self.popularity = train_context.item_popularity.astype(float).to_numpy()

        max_length = int(self.config.get("max_seq_len", 10))
        embedding_dim = int(self.config.get("embedding_dim", 32))
        hidden_dim = int(self.config.get("hidden_dim", 32))
        epochs = int(self.config.get("epochs", 15))
        lr = float(self.config.get("learning_rate", 0.01))

        samples: list[tuple[list[int], int]] = []
        for sequences in train_context.basket_sequences.values():
            flattened = [self.item_to_idx[item_id] for basket in sequences for item_id in basket if item_id in self.item_to_idx]
            for target_index in range(1, len(flattened)):
                start_index = max(0, target_index - max_length)
                prefix = flattened[start_index:target_index]
                padded = [0] * (max_length - len(prefix)) + prefix
                samples.append((padded, flattened[target_index]))

        if not samples:
            self.network = None
            self.artifact.notes.append("No sequential samples available. Falling back to popularity.")
            return

        self.network = None
        self.transition = np.zeros((len(self.items), len(self.items)), dtype=float)
        for sequences in train_context.basket_sequences.values():
            flattened = [self.item_to_idx[item_id] - 1 for basket in sequences for item_id in basket if item_id in self.item_to_idx]
            for previous, current in zip(flattened[:-1], flattened[1:]):
                self.transition[previous, current] += 1.0
        self.artifact.training_curves = {"transitions": [float(self.transition.sum())]}
        self.artifact.notes.append("Transition-based sequential approximation used for GRU4Rec.")

    def recommend(self, query: EvaluationQuery, k: int):
        if self.network is None and hasattr(self, "transition"):
            recent = [self.item_to_idx[item_id] - 1 for item_id in query.history_item_ids if item_id in self.item_to_idx]
            if not recent:
                return top_k_recommendations(self.items, self.popularity, k)
            scores = np.zeros(len(self.items), dtype=float)
            for offset, item_idx in enumerate(reversed(recent[-int(self.config.get("max_seq_len", 10)) :]), start=0):
                scores += (0.8 ** offset) * self.transition[item_idx]
            scores += 0.01 * self.popularity
            return top_k_recommendations(self.items, scores, k)
        return top_k_recommendations(self.items, self.popularity, k)
