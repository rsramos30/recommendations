from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from ctmbr.evaluation.pipeline import Recommendation
from ctmbr.training.context import EvaluationQuery, TrainingContext


@dataclass
class ModelArtifact:
    training_curves: dict
    notes: list[str]


class BaseRecommender(ABC):
    name: str

    def __init__(self, config: dict | None = None):
        self.config = config or {}
        self.artifact = ModelArtifact(training_curves={}, notes=[])

    @abstractmethod
    def fit(self, train_context: TrainingContext) -> None:
        raise NotImplementedError

    @abstractmethod
    def recommend(self, query: EvaluationQuery, k: int) -> list[Recommendation]:
        raise NotImplementedError

    def recommend_batch(self, queries: list[EvaluationQuery], k: int) -> dict[str, list[Recommendation]]:
        return {query.query_id: self.recommend(query, k) for query in queries}
