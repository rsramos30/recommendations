from __future__ import annotations

import json
from dataclasses import dataclass

import pandas as pd
from scipy import sparse

from ctmbr.data.canonical import CanonicalDataset
from ctmbr.data.splits import SplitArtifacts


@dataclass
class EvaluationQuery:
    query_id: str
    user_id: str
    partition: str
    history_basket_ids: list[str]
    history_item_ids: list[str]
    target_item_ids: list[str]


@dataclass
class TrainingContext:
    dataset: CanonicalDataset
    split: SplitArtifacts
    interactions: pd.DataFrame
    train_baskets: pd.DataFrame
    basket_item_lookup: dict[str, list[str]]
    basket_sequences: dict[str, list[list[str]]]
    users: list[str]
    items: list[str]
    user_to_idx: dict[str, int]
    item_to_idx: dict[str, int]
    user_item_matrix: sparse.csr_matrix
    item_popularity: pd.Series
    item_metadata: pd.DataFrame

    def build_queries(self, partition: str) -> list[EvaluationQuery]:
        records = []
        queries = self.split.queries.loc[self.split.queries["partition"] == partition].copy()
        for row in queries.itertuples(index=False):
            history_basket_ids = json.loads(row.history_basket_ids_json)
            history_item_ids: list[str] = []
            for basket_id in history_basket_ids:
                history_item_ids.extend(self.basket_item_lookup.get(basket_id, []))
            records.append(
                EvaluationQuery(
                    query_id=str(row.target_basket_id),
                    user_id=str(row.user_id),
                    partition=partition,
                    history_basket_ids=history_basket_ids,
                    history_item_ids=history_item_ids,
                    target_item_ids=json.loads(row.target_item_ids_json),
                )
            )
        return records


def build_training_context(dataset: CanonicalDataset, split: SplitArtifacts) -> TrainingContext:
    partition_map = split.basket_partitions[["basket_id", "partition"]]
    train_baskets = dataset.baskets.merge(partition_map, on="basket_id", how="inner")
    train_baskets = train_baskets.loc[train_baskets["partition"] == "train"].copy()
    train_baskets["timestamp"] = pd.to_datetime(train_baskets["timestamp"], utc=True)

    interactions = (
        dataset.basket_items.merge(train_baskets[["basket_id", "user_id", "timestamp"]], on="basket_id", how="inner")
        .sort_values(["user_id", "timestamp", "basket_id", "position", "item_id"])
        .reset_index(drop=True)
    )

    basket_item_lookup = (
        dataset.basket_items.sort_values(["basket_id", "position", "item_id"])
        .groupby("basket_id")["item_id"]
        .apply(list)
        .to_dict()
    )
    basket_sequences = (
        train_baskets.sort_values(["user_id", "timestamp", "basket_id"])
        .groupby("user_id")["basket_id"]
        .apply(lambda basket_ids: [basket_item_lookup[basket_id] for basket_id in basket_ids])
        .to_dict()
    )

    users = sorted(dataset.users["user_id"].astype(str).unique().tolist())
    items = sorted(dataset.items["item_id"].astype(str).unique().tolist())
    user_to_idx = {user_id: index for index, user_id in enumerate(users)}
    item_to_idx = {item_id: index for index, item_id in enumerate(items)}

    interaction_counts = (
        interactions.groupby(["user_id", "item_id"])
        .size()
        .reset_index(name="value")
    )
    matrix = sparse.coo_matrix(
        (
            interaction_counts["value"].astype(float),
            (
                interaction_counts["user_id"].map(user_to_idx),
                interaction_counts["item_id"].map(item_to_idx),
            ),
        ),
        shape=(len(users), len(items)),
    ).tocsr()

    item_popularity = interactions.groupby("item_id").size().reindex(items, fill_value=0)
    item_metadata = dataset.items.set_index("item_id").reindex(items)

    return TrainingContext(
        dataset=dataset,
        split=split,
        interactions=interactions,
        train_baskets=train_baskets,
        basket_item_lookup=basket_item_lookup,
        basket_sequences=basket_sequences,
        users=users,
        items=items,
        user_to_idx=user_to_idx,
        item_to_idx=item_to_idx,
        user_item_matrix=matrix,
        item_popularity=item_popularity,
        item_metadata=item_metadata,
    )
