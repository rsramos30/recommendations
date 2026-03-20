from __future__ import annotations

from ctmbr.baselines.base import BaseRecommender


def create_recommender(model_config: dict) -> BaseRecommender:
    family = model_config["family"]
    parameters = model_config.get("parameters", {})
    if family == "popularity":
        from ctmbr.baselines.popularity import PopularityRecommender

        return PopularityRecommender(parameters)
    if family == "itemknn":
        from ctmbr.baselines.itemknn import ItemKNNRecommender

        return ItemKNNRecommender(parameters)
    if family == "bprmf":
        from ctmbr.baselines.bprmf import BPRMFRecommender

        return BPRMFRecommender(parameters)
    if family == "lightgcn":
        from ctmbr.baselines.lightgcn import LightGCNRecommender

        return LightGCNRecommender(parameters)
    if family == "gru4rec":
        from ctmbr.baselines.gru4rec import GRU4RecRecommender

        return GRU4RecRecommender(parameters)
    if family == "ctmbr":
        from ctmbr.models.ctmbr import CTMBRRecommender

        return CTMBRRecommender(parameters)
    raise ValueError(f"Unsupported model family: {family}")
