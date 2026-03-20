from __future__ import annotations

import json
from dataclasses import dataclass

import pandas as pd

from ctmbr.data.canonical import CanonicalDataset
from ctmbr.data.splits import SplitArtifacts


@dataclass
class TemporalSequenceRecord:
    user_id: str
    ordered_baskets: list[str]
    time_gaps: list[float]
    sequence_length: int


def build_temporal_sequence_view(dataset: CanonicalDataset, split: SplitArtifacts | None = None) -> list[TemporalSequenceRecord]:
    baskets = dataset.baskets.copy()
    baskets["timestamp"] = pd.to_datetime(baskets["timestamp"], utc=True)
    if split is not None:
        train_baskets = set(split.basket_partitions.loc[split.basket_partitions["partition"] == "train", "basket_id"])
        baskets = baskets[baskets["basket_id"].isin(train_baskets)]

    records: list[TemporalSequenceRecord] = []
    for user_id, frame in baskets.sort_values(["user_id", "timestamp", "basket_id"]).groupby("user_id"):
        ordered = frame.sort_values(["timestamp", "basket_id"])
        basket_ids = ordered["basket_id"].tolist()
        timestamps = ordered["timestamp"].tolist()
        gaps = []
        for current, previous in zip(timestamps[1:], timestamps[:-1]):
            gaps.append((current - previous).total_seconds() / 86400.0)
        records.append(
            TemporalSequenceRecord(
                user_id=user_id,
                ordered_baskets=basket_ids,
                time_gaps=gaps,
                sequence_length=len(basket_ids),
            )
        )
    return records


@dataclass
class HeterogeneousGraphView:
    user_basket_edges: pd.DataFrame
    basket_item_edges: pd.DataFrame
    item_category_edges: pd.DataFrame
    item_brand_edges: pd.DataFrame
    item_item_edges: pd.DataFrame


def build_heterogeneous_graph_view(dataset: CanonicalDataset, split: SplitArtifacts | None = None) -> HeterogeneousGraphView:
    baskets = dataset.baskets[["basket_id", "user_id"]].copy()
    basket_items = dataset.basket_items[["basket_id", "item_id"]].copy()
    if split is not None:
        train_baskets = set(split.basket_partitions.loc[split.basket_partitions["partition"] == "train", "basket_id"])
        baskets = baskets[baskets["basket_id"].isin(train_baskets)]
        basket_items = basket_items[basket_items["basket_id"].isin(train_baskets)]

    item_meta = dataset.items[["item_id", "category", "brand"]].copy()
    item_category = item_meta[["item_id", "category"]].rename(columns={"category": "category_id"})
    item_brand = item_meta[["item_id", "brand"]].rename(columns={"brand": "brand_id"})

    pairs = basket_items.merge(basket_items, on="basket_id", suffixes=("_left", "_right"))
    pairs = pairs[pairs["item_id_left"] != pairs["item_id_right"]]
    item_item = (
        pairs.groupby(["item_id_left", "item_id_right"], as_index=False)
        .size()
        .rename(columns={"size": "weight"})
    )

    return HeterogeneousGraphView(
        user_basket_edges=baskets.rename(columns={"user_id": "src_user_id", "basket_id": "dst_basket_id"}),
        basket_item_edges=basket_items.rename(columns={"basket_id": "src_basket_id", "item_id": "dst_item_id"}),
        item_category_edges=item_category,
        item_brand_edges=item_brand,
        item_item_edges=item_item,
    )


def query_history_from_split(split: SplitArtifacts, partition: str) -> pd.DataFrame:
    queries = split.queries.loc[split.queries["partition"] == partition].copy()
    queries["history_basket_ids"] = queries["history_basket_ids_json"].map(json.loads)
    queries["target_item_ids"] = queries["target_item_ids_json"].map(json.loads)
    return queries
