from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from ctmbr.data.canonical import CanonicalDataset
from ctmbr.utils.io import read_dataframe, read_json, write_dataframe, write_json


@dataclass
class SplitArtifacts:
    split_id: str
    dataset_name: str
    path: Path
    basket_partitions: pd.DataFrame
    queries: pd.DataFrame
    manifest: dict

    @classmethod
    def load(cls, path: Path) -> "SplitArtifacts":
        manifest = read_json(path / "split_manifest.json")
        return cls(
            split_id=manifest["split_id"],
            dataset_name=manifest["dataset_name"],
            path=path,
            basket_partitions=read_dataframe(path / "basket_partitions.parquet"),
            queries=read_dataframe(path / "queries.parquet"),
            manifest=manifest,
        )


def generate_chronological_split(
    dataset: CanonicalDataset,
    output_dir: Path,
    seed: int = 42,
) -> SplitArtifacts:
    baskets = dataset.baskets.copy()
    baskets["timestamp"] = pd.to_datetime(baskets["timestamp"], utc=True)
    baskets = baskets.sort_values(["user_id", "timestamp", "basket_id"]).reset_index(drop=True)
    split_id = f"{dataset.dataset_name}-chronological-seed{seed}"

    partition_rows: list[dict] = []
    query_rows: list[dict] = []

    basket_item_map = (
        dataset.basket_items.groupby("basket_id")["item_id"]
        .apply(list)
        .to_dict()
    )

    for user_id, frame in baskets.groupby("user_id", sort=False):
        ordered = frame.sort_values(["timestamp", "basket_id"])
        basket_ids = ordered["basket_id"].tolist()
        timestamps = ordered["timestamp"].tolist()
        history: list[str] = []
        if len(basket_ids) == 1:
            target_layout = [("train", basket_ids[0])]
        elif len(basket_ids) == 2:
            target_layout = [("train", basket_ids[0]), ("test", basket_ids[1])]
        else:
            target_layout = [("train", basket_id) for basket_id in basket_ids[:-2]]
            target_layout.extend([("valid", basket_ids[-2]), ("test", basket_ids[-1])])

        for index, (partition, basket_id) in enumerate(target_layout):
            partition_rows.append(
                {
                    "basket_id": basket_id,
                    "user_id": user_id,
                    "partition": partition,
                    "timestamp": timestamps[index],
                }
            )
            if partition in {"valid", "test"}:
                query_rows.append(
                    {
                        "user_id": user_id,
                        "partition": partition,
                        "target_basket_id": basket_id,
                        "history_basket_ids_json": json.dumps(history),
                        "target_item_ids_json": json.dumps(basket_item_map.get(basket_id, [])),
                    }
                )
            history.append(basket_id)

    partitions = pd.DataFrame(partition_rows)
    queries = pd.DataFrame(query_rows)
    output_dir.mkdir(parents=True, exist_ok=True)
    write_dataframe(output_dir / "basket_partitions.parquet", partitions)
    write_dataframe(output_dir / "queries.parquet", queries)

    manifest = {
        "split_id": split_id,
        "dataset_name": dataset.dataset_name,
        "split_type": "chronological",
        "seed": seed,
        "parameters_json": {
            "strategy": "per_user_last_valid_test",
            "valid_baskets": 1,
            "test_baskets": 1,
        },
        "train_ref": str(output_dir / "basket_partitions.parquet"),
        "valid_ref": str(output_dir / "queries.parquet"),
        "test_ref": str(output_dir / "queries.parquet"),
        "row_counts": {
            "basket_partitions": int(len(partitions)),
            "queries": int(len(queries)),
        },
    }
    write_json(output_dir / "split_manifest.json", manifest)
    return SplitArtifacts(
        split_id=split_id,
        dataset_name=dataset.dataset_name,
        path=output_dir,
        basket_partitions=partitions,
        queries=queries,
        manifest=manifest,
    )


def ensure_chronological_split(dataset: CanonicalDataset, splits_root: Path, seed: int = 42) -> SplitArtifacts:
    split_path = splits_root / dataset.dataset_name / f"chronological-seed{seed}"
    if split_path.exists():
        return SplitArtifacts.load(split_path)
    return generate_chronological_split(dataset, split_path, seed=seed)
