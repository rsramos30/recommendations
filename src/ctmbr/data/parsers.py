from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from ctmbr.data.canonical import CanonicalDataset, build_manifest


def _as_metadata_json(record: dict) -> str:
    clean = {key: value for key, value in record.items() if pd.notna(value)}
    return json.dumps(clean, ensure_ascii=False)


def parse_hm_dataset(
    raw_dir: Path,
    dataset_name: str,
    dataset_version: str,
    source: str,
    license_name: str,
    canonical_dir: Path,
) -> CanonicalDataset:
    customers = pd.read_csv(raw_dir / "customers.csv", dtype=str)
    articles = pd.read_csv(raw_dir / "articles.csv", dtype=str)
    transactions = pd.read_csv(raw_dir / "transactions_train.csv", dtype=str)

    users = customers.rename(columns={"customer_id": "user_id"})[["user_id"]].drop_duplicates()

    items = pd.DataFrame(
        {
            "item_id": articles["article_id"].astype(str),
            "title": articles.get("prod_name", pd.Series([""] * len(articles))).fillna(""),
            "description": articles.get("detail_desc", pd.Series([""] * len(articles))).fillna(""),
            "brand": articles.get("department_name", pd.Series(["unknown"] * len(articles))).fillna("unknown"),
            "category": articles.get("product_type_name", pd.Series(["unknown"] * len(articles))).fillna("unknown"),
            "metadata_json": articles.apply(
                lambda row: _as_metadata_json(
                    {
                        "product_group_name": row.get("product_group_name"),
                        "graphical_appearance_name": row.get("graphical_appearance_name"),
                        "colour_group_name": row.get("colour_group_name"),
                        "section_name": row.get("section_name"),
                        "garment_group_name": row.get("garment_group_name"),
                    }
                ),
                axis=1,
            ),
        }
    ).drop_duplicates(subset=["item_id"])

    transactions["timestamp"] = pd.to_datetime(transactions["t_dat"], utc=True)
    transactions["basket_id"] = (
        transactions["customer_id"].astype(str)
        + "-"
        + transactions["timestamp"].dt.strftime("%Y%m%d")
        + "-"
        + transactions.get("sales_channel_id", pd.Series(["1"] * len(transactions))).astype(str)
    )
    transactions["position"] = transactions.groupby("basket_id").cumcount() + 1

    baskets = (
        transactions.groupby("basket_id", as_index=False)
        .agg(
            user_id=("customer_id", "first"),
            timestamp=("timestamp", "first"),
            context_json=("sales_channel_id", lambda value: json.dumps({"sales_channel_id": str(value.iloc[0])})),
        )
        .assign(basket_id=lambda frame: frame["basket_id"].astype(str))
    )

    basket_items = (
        transactions.groupby(["basket_id", "article_id"], as_index=False)
        .agg(quantity=("article_id", "count"), position=("position", "min"))
        .rename(columns={"article_id": "item_id"})
    )

    manifest = build_manifest(
        dataset_name=dataset_name,
        dataset_version=dataset_version,
        source=source,
        license_name=license_name,
        canonical_path=canonical_dir,
        users=users,
        items=items,
        baskets=baskets,
        basket_items=basket_items,
    )

    return CanonicalDataset(
        dataset_name=dataset_name,
        dataset_version=dataset_version,
        source=source,
        license_name=license_name,
        users=users,
        items=items,
        baskets=baskets,
        basket_items=basket_items,
        manifest=manifest,
    )


def parse_instacart_dataset(
    raw_dir: Path,
    dataset_name: str,
    dataset_version: str,
    source: str,
    license_name: str,
    canonical_dir: Path,
) -> CanonicalDataset:
    aisles = pd.read_csv(raw_dir / "aisles.csv", dtype=str)
    departments = pd.read_csv(raw_dir / "departments.csv", dtype=str)
    products = pd.read_csv(raw_dir / "products.csv", dtype=str)
    orders = pd.read_csv(raw_dir / "orders.csv", dtype=str)
    prior = pd.read_csv(raw_dir / "order_products__prior.csv", dtype=str)
    train_path = raw_dir / "order_products__train.csv"
    frames = [prior]
    if train_path.exists():
        frames.append(pd.read_csv(train_path, dtype=str))
    order_products = pd.concat(frames, ignore_index=True)

    items = (
        products.merge(aisles, on="aisle_id", how="left")
        .merge(departments, on="department_id", how="left")
        .rename(
            columns={
                "product_id": "item_id",
                "product_name": "title",
                "department": "brand",
                "aisle": "category",
            }
        )
    )
    items["description"] = ""
    items["metadata_json"] = items.apply(
        lambda row: _as_metadata_json({"aisle": row.get("category"), "department": row.get("brand")}),
        axis=1,
    )
    items = items[["item_id", "title", "description", "brand", "category", "metadata_json"]].drop_duplicates(
        subset=["item_id"]
    )

    orders["days_since_prior_order"] = orders["days_since_prior_order"].fillna("0")
    orders["days_since_prior_order"] = orders["days_since_prior_order"].astype(float)
    orders = orders.sort_values(["user_id", "order_number", "order_id"]).reset_index(drop=True)
    user_offsets = pd.factorize(orders["user_id"])[0]
    orders["elapsed_days"] = orders.groupby("user_id")["days_since_prior_order"].cumsum() + user_offsets
    anchor = pd.Timestamp("2020-01-01", tz="UTC")
    orders["timestamp"] = orders["elapsed_days"].map(lambda day: anchor + pd.Timedelta(days=float(day)))
    orders["context_json"] = orders.apply(
        lambda row: _as_metadata_json(
            {
                "eval_set": row.get("eval_set"),
                "order_number": row.get("order_number"),
                "order_dow": row.get("order_dow"),
                "order_hour_of_day": row.get("order_hour_of_day"),
            }
        ),
        axis=1,
    )

    baskets = orders.rename(columns={"order_id": "basket_id"})[["basket_id", "user_id", "timestamp", "context_json"]]
    users = orders[["user_id"]].drop_duplicates()
    basket_items = order_products.rename(columns={"order_id": "basket_id", "product_id": "item_id"})
    basket_items["quantity"] = 1
    basket_items["position"] = basket_items.get("add_to_cart_order", pd.Series([1] * len(basket_items))).astype(int)
    basket_items = basket_items[["basket_id", "item_id", "quantity", "position"]]

    manifest = build_manifest(
        dataset_name=dataset_name,
        dataset_version=dataset_version,
        source=source,
        license_name=license_name,
        canonical_path=canonical_dir,
        users=users,
        items=items,
        baskets=baskets,
        basket_items=basket_items,
    )

    return CanonicalDataset(
        dataset_name=dataset_name,
        dataset_version=dataset_version,
        source=source,
        license_name=license_name,
        users=users,
        items=items,
        baskets=baskets,
        basket_items=basket_items,
        manifest=manifest,
    )
