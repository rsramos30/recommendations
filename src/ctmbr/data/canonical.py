from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from ctmbr.utils.io import read_dataframe, read_json, write_dataframe, write_json


@dataclass
class CanonicalDataset:
    dataset_name: str
    dataset_version: str
    source: str
    license_name: str
    users: pd.DataFrame
    items: pd.DataFrame
    baskets: pd.DataFrame
    basket_items: pd.DataFrame
    manifest: dict[str, Any]

    def save(self, path: Path) -> None:
        write_dataframe(path / "users.parquet", self.users)
        write_dataframe(path / "items.parquet", self.items)
        write_dataframe(path / "baskets.parquet", self.baskets)
        write_dataframe(path / "basket_items.parquet", self.basket_items)
        write_json(path / "dataset_manifest.json", self.manifest)

    @classmethod
    def load(cls, path: Path) -> "CanonicalDataset":
        manifest = read_json(path / "dataset_manifest.json")
        return cls(
            dataset_name=manifest["dataset_name"],
            dataset_version=manifest["dataset_version"],
            source=manifest["source"],
            license_name=manifest["license"],
            users=read_dataframe(path / "users.parquet"),
            items=read_dataframe(path / "items.parquet"),
            baskets=read_dataframe(path / "baskets.parquet"),
            basket_items=read_dataframe(path / "basket_items.parquet"),
            manifest=manifest,
        )

    @property
    def path(self) -> str:
        return str(self.manifest.get("canonical_path", ""))

    @property
    def time_range(self) -> dict[str, str]:
        return self.manifest["time_range"]


def build_manifest(
    dataset_name: str,
    dataset_version: str,
    source: str,
    license_name: str,
    canonical_path: Path,
    users: pd.DataFrame,
    items: pd.DataFrame,
    baskets: pd.DataFrame,
    basket_items: pd.DataFrame,
) -> dict[str, Any]:
    timestamps = pd.to_datetime(baskets["timestamp"], utc=True)
    return {
        "dataset_name": dataset_name,
        "dataset_version": dataset_version,
        "source": source,
        "license": license_name,
        "created_at": pd.Timestamp.utcnow().isoformat(),
        "canonical_path": str(canonical_path),
        "row_counts": {
            "users": int(len(users)),
            "items": int(len(items)),
            "baskets": int(len(baskets)),
            "basket_items": int(len(basket_items)),
        },
        "time_range": {
            "min_timestamp": timestamps.min().isoformat(),
            "max_timestamp": timestamps.max().isoformat(),
        },
    }
