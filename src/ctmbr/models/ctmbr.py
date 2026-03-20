from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass

import numpy as np
from scipy import sparse

from ctmbr.baselines.base import BaseRecommender
from ctmbr.baselines.utils import top_k_recommendations
from ctmbr.training.context import EvaluationQuery, TrainingContext


def _stable_hash(token: str, modulo: int) -> int:
    digest = hashlib.sha1(token.encode("utf-8")).hexdigest()
    return int(digest[:8], 16) % modulo


def _tokenize(text: str) -> list[str]:
    return [token.strip().lower() for token in text.split() if token.strip()]


@dataclass
class Explanation:
    user_id: str
    item_id: str
    score: float
    components: dict[str, float]
    support_items: list[dict]
    counterfactual: dict


class CTMBRRecommender(BaseRecommender):
    name = "ctmbr"

    def fit(self, train_context: TrainingContext) -> None:
        self.items = train_context.items
        self.item_to_idx = train_context.item_to_idx
        self.train_context = train_context

        self.recent_window = int(self.config.get("recent_window", 6))
        self.feature_dim = int(self.config.get("feature_dim", 64))
        self.use_structural = bool(self.config.get("use_structural", True))
        self.use_temporal = bool(self.config.get("use_temporal", True))
        self.use_multimodal = bool(self.config.get("use_multimodal", True))
        self.use_causal = bool(self.config.get("use_causal", True))
        self.use_explainability = bool(self.config.get("use_explainability", True))
        self.structural_weight = float(self.config.get("structural_weight", 0.35))
        self.temporal_weight = float(self.config.get("temporal_weight", 0.35))
        self.multimodal_weight = float(self.config.get("multimodal_weight", 0.2))
        self.stable_weight = float(self.config.get("stable_weight", 0.1))
        self.recency_decay = float(self.config.get("recency_decay", 0.75))

        self.item_feature_matrix = self._build_item_feature_matrix(train_context)
        self.item_similarity = self._build_item_similarity(train_context)
        self.popularity = train_context.item_popularity.astype(float).to_numpy()
        self.inverse_propensity = 1.0 / np.sqrt(np.maximum(self.popularity, 1.0))
        self.artifact.training_curves = {"fit_steps": [1.0]}

    def _build_item_feature_matrix(self, train_context: TrainingContext) -> np.ndarray:
        features = np.zeros((len(train_context.items), self.feature_dim), dtype=float)
        metadata = train_context.dataset.items.set_index("item_id")

        for item_id in train_context.items:
            row = metadata.loc[item_id]
            tokens = []
            tokens.extend(_tokenize(str(row.get("title", ""))))
            tokens.extend(_tokenize(str(row.get("description", ""))))
            tokens.extend(_tokenize(str(row.get("brand", ""))))
            tokens.extend(_tokenize(str(row.get("category", ""))))
            raw_metadata = row.get("metadata_json", "")
            if isinstance(raw_metadata, str) and raw_metadata:
                try:
                    metadata_json = json.loads(raw_metadata)
                except json.JSONDecodeError:
                    metadata_json = {}
                for value in metadata_json.values():
                    tokens.extend(_tokenize(str(value)))
            for token in tokens:
                features[self.item_to_idx[item_id], _stable_hash(token, self.feature_dim)] += 1.0

        norms = np.linalg.norm(features, axis=1, keepdims=True)
        norms[norms == 0.0] = 1.0
        return features / norms

    def _build_item_similarity(self, train_context: TrainingContext) -> np.ndarray:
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
        cooccurrence = (matrix.T @ matrix).astype(float).toarray()
        np.fill_diagonal(cooccurrence, 0.0)
        scale = np.sqrt(np.outer(item_frequency, item_frequency))
        scale[scale == 0.0] = 1.0
        similarity = cooccurrence / scale
        np.fill_diagonal(similarity, 0.0)
        return similarity

    def _history_indices(self, query: EvaluationQuery) -> list[int]:
        return [self.item_to_idx[item_id] for item_id in query.history_item_ids if item_id in self.item_to_idx]

    def score_components(self, query: EvaluationQuery) -> dict[str, np.ndarray]:
        history_indices = self._history_indices(query)
        if not history_indices:
            base = self.popularity.copy()
            return {
                "stable": base / (base.sum() or 1.0),
                "structural": np.zeros_like(base),
                "temporal": np.zeros_like(base),
                "multimodal": np.zeros_like(base),
            }

        history_array = np.array(history_indices, dtype=int)
        recent = history_array[-self.recent_window :]

        stable_scores = np.zeros(len(self.items), dtype=float)
        unique, counts = np.unique(history_array, return_counts=True)
        stable_scores[unique] = counts / counts.sum()

        structural_scores = self.item_similarity[history_array].mean(axis=0) if self.use_structural else np.zeros(len(self.items))

        temporal_scores = np.zeros(len(self.items), dtype=float)
        if self.use_temporal:
            for offset, item_idx in enumerate(reversed(recent), start=0):
                temporal_scores += (self.recency_decay ** offset) * self.item_similarity[item_idx]

        multimodal_scores = np.zeros(len(self.items), dtype=float)
        if self.use_multimodal:
            profile = self.item_feature_matrix[history_array].mean(axis=0)
            norm = np.linalg.norm(profile) or 1.0
            multimodal_scores = self.item_feature_matrix @ (profile / norm)

        return {
            "stable": stable_scores,
            "structural": structural_scores,
            "temporal": temporal_scores,
            "multimodal": multimodal_scores,
        }

    def score(self, query: EvaluationQuery) -> np.ndarray:
        components = self.score_components(query)
        score = np.zeros(len(self.items), dtype=float)
        score += self.stable_weight * components["stable"]
        if self.use_structural:
            score += self.structural_weight * components["structural"]
        if self.use_temporal:
            score += self.temporal_weight * components["temporal"]
        if self.use_multimodal:
            score += self.multimodal_weight * components["multimodal"]
        if self.use_causal:
            score = score * self.inverse_propensity
        score += 0.01 * self.popularity
        return score

    def recommend(self, query: EvaluationQuery, k: int):
        scores = self.score(query)
        return top_k_recommendations(self.items, scores, k)

    def explain(self, query: EvaluationQuery, item_id: str) -> Explanation:
        item_idx = self.item_to_idx[item_id]
        components = self.score_components(query)
        total_score = self.score(query)[item_idx]

        support_rows = []
        for offset, history_item_id in enumerate(reversed(query.history_item_ids[-self.recent_window :]), start=0):
            if history_item_id not in self.item_to_idx:
                continue
            history_idx = self.item_to_idx[history_item_id]
            structural = float(self.item_similarity[history_idx, item_idx])
            temporal = float((self.recency_decay ** offset) * self.item_similarity[history_idx, item_idx])
            multimodal = float(self.item_feature_matrix[history_idx] @ self.item_feature_matrix[item_idx])
            support_rows.append(
                {
                    "history_item_id": history_item_id,
                    "structural": structural,
                    "temporal": temporal,
                    "multimodal": multimodal,
                    "contribution": (
                        self.structural_weight * structural
                        + self.temporal_weight * temporal
                        + self.multimodal_weight * multimodal
                    ),
                }
            )
        support_rows.sort(key=lambda row: row["contribution"], reverse=True)

        counterfactual = {
            "removed_item_id": None,
            "score_drop": 0.0,
            "counterfactual_score": total_score,
        }
        if support_rows:
            removed_item_id = support_rows[0]["history_item_id"]
            reduced_query = EvaluationQuery(
                query_id=query.query_id,
                user_id=query.user_id,
                partition=query.partition,
                history_basket_ids=query.history_basket_ids,
                history_item_ids=[value for value in query.history_item_ids if value != removed_item_id],
                target_item_ids=query.target_item_ids,
            )
            reduced_score = float(self.score(reduced_query)[item_idx])
            counterfactual = {
                "removed_item_id": removed_item_id,
                "score_drop": total_score - reduced_score,
                "counterfactual_score": reduced_score,
            }

        return Explanation(
            user_id=query.user_id,
            item_id=item_id,
            score=float(total_score),
            components={
                "stable": float(self.stable_weight * components["stable"][item_idx]),
                "structural": float(self.structural_weight * components["structural"][item_idx]),
                "temporal": float(self.temporal_weight * components["temporal"][item_idx]),
                "multimodal": float(self.multimodal_weight * components["multimodal"][item_idx]),
                "causal_adjustment": float(self.inverse_propensity[item_idx] if self.use_causal else 1.0),
            },
            support_items=support_rows[:5],
            counterfactual=counterfactual,
        )
