from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from ctmbr.data.canonical import CanonicalDataset

REQUIRED_COLUMNS = {
    "users": {"user_id"},
    "items": {"item_id"},
    "baskets": {"basket_id", "user_id", "timestamp"},
    "basket_items": {"basket_id", "item_id"},
}


@dataclass
class ValidationResult:
    valid: bool
    errors: list[str]


def _check_required_columns(name: str, frame: pd.DataFrame, errors: list[str]) -> None:
    missing = REQUIRED_COLUMNS[name] - set(frame.columns)
    if missing:
        errors.append(f"{name} missing required columns: {sorted(missing)}")


def validate_canonical_dataset(dataset: CanonicalDataset) -> ValidationResult:
    errors: list[str] = []
    for name, frame in {
        "users": dataset.users,
        "items": dataset.items,
        "baskets": dataset.baskets,
        "basket_items": dataset.basket_items,
    }.items():
        _check_required_columns(name, frame, errors)

    if errors:
        return ValidationResult(valid=False, errors=errors)

    if dataset.baskets["timestamp"].isna().any():
        errors.append("baskets.timestamp contains null values")

    user_ids = set(dataset.users["user_id"].astype(str))
    item_ids = set(dataset.items["item_id"].astype(str))
    basket_ids = set(dataset.baskets["basket_id"].astype(str))
    basket_user_ids = set(dataset.baskets["user_id"].astype(str))
    basket_item_baskets = set(dataset.basket_items["basket_id"].astype(str))
    basket_item_items = set(dataset.basket_items["item_id"].astype(str))

    if not basket_user_ids <= user_ids:
        missing_users = sorted(basket_user_ids - user_ids)[:10]
        errors.append(f"baskets.user_id references unknown users: {missing_users}")

    if not basket_item_baskets <= basket_ids:
        missing_baskets = sorted(basket_item_baskets - basket_ids)[:10]
        errors.append(f"basket_items.basket_id references unknown baskets: {missing_baskets}")

    if not basket_item_items <= item_ids:
        missing_items = sorted(basket_item_items - item_ids)[:10]
        errors.append(f"basket_items.item_id references unknown items: {missing_items}")

    return ValidationResult(valid=not errors, errors=errors)


def load_and_validate_canonical_dataset(path: Path) -> ValidationResult:
    return validate_canonical_dataset(CanonicalDataset.load(path))
