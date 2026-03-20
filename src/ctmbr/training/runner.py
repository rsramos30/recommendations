from __future__ import annotations

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from ctmbr.baselines.factory import create_recommender
from ctmbr.config import load_yaml_config
from ctmbr.data.canonical import CanonicalDataset
from ctmbr.data.pipeline import prepare_dataset
from ctmbr.data.splits import SplitArtifacts, ensure_chronological_split
from ctmbr.evaluation.pipeline import Recommendation, evaluate_rankings, rankings_to_frame
from ctmbr.explain.core import export_ctmbr_explanations
from ctmbr.models.ctmbr import CTMBRRecommender
from ctmbr.paths import ProjectPaths
from ctmbr.registry import RunRegistry
from ctmbr.training.context import TrainingContext, build_training_context
from ctmbr.utils.io import read_json, write_json
from ctmbr.utils.seed import seed_everything
from ctmbr.utils.tabular import dataframe_to_markdown

logger = logging.getLogger(__name__)


def _ensure_dataset(paths: ProjectPaths, dataset_config: dict) -> CanonicalDataset:
    canonical_dir = paths.root / dataset_config["canonical_dir"]
    manifest = canonical_dir / "dataset_manifest.json"
    if not manifest.exists():
        prepare_dataset(paths, dataset_config)
    return CanonicalDataset.load(canonical_dir)


def _ensure_split(paths: ProjectPaths, dataset: CanonicalDataset, dataset_config: dict, experiment_config: dict) -> SplitArtifacts:
    seed = int(experiment_config.get("seed", dataset_config.get("split_seed", 42)))
    return ensure_chronological_split(dataset, paths.splits, seed=seed)


def _build_metrics_payload(partition_metrics: dict[str, dict[str, float]], k: int) -> dict:
    primary_partition = "test" if "test" in partition_metrics else next(iter(partition_metrics))
    primary_metrics = {
        f"recall@{k}": partition_metrics[primary_partition].get(f"recall@{k}", 0.0),
        f"ndcg@{k}": partition_metrics[primary_partition].get(f"ndcg@{k}", 0.0),
    }
    secondary_metrics = {
        "catalog_coverage": partition_metrics[primary_partition].get("catalog_coverage", 0.0),
        f"long_tail_recall@{k}": partition_metrics[primary_partition].get(f"long_tail_recall@{k}", 0.0),
        "calibration_error": partition_metrics[primary_partition].get("calibration_error", 0.0),
    }
    return {
        "primary_metrics": primary_metrics,
        "secondary_metrics": secondary_metrics,
        "slice_metrics": partition_metrics,
    }


def _build_summary(model_config: dict, dataset_config: dict, metrics: dict, run_id: str) -> str:
    primary_metrics = metrics["primary_metrics"]
    secondary_metrics = metrics["secondary_metrics"]
    return "\n".join(
        [
            f"# Run Summary: {run_id}",
            "",
            f"- objective: benchmark `{model_config['name']}` on `{dataset_config['name']}`",
            f"- model: `{model_config['name']}`",
            f"- dataset: `{dataset_config['name']}`",
            "",
            "## Main Metrics",
            "",
            *(f"- {name}: `{value:.4f}`" for name, value in primary_metrics.items()),
            *(f"- {name}: `{value:.4f}`" for name, value in secondary_metrics.items()),
            "",
            "## Interpretation",
            "",
            "This run follows the canonical next-basket protocol with a per-user chronological split.",
            "Use it as a paper candidate if the benchmark figure and summary table remain stable after reruns.",
            "",
            "- recommendation_for_paper: `candidate`",
        ]
    )


def _write_run_tables_and_figures(run_dir: Path, metadata: dict, metrics: dict, k: int) -> None:
    table_frame = pd.DataFrame(
        [
            {
                "dataset": metadata["dataset_name"],
                "model": metadata["model_name"],
                f"recall@{k}": metrics["primary_metrics"][f"recall@{k}"],
                f"ndcg@{k}": metrics["primary_metrics"][f"ndcg@{k}"],
                "catalog_coverage": metrics["secondary_metrics"]["catalog_coverage"],
                f"long_tail_recall@{k}": metrics["secondary_metrics"][f"long_tail_recall@{k}"],
                "notes": "chronological split",
            }
        ]
    )
    table_frame.to_csv(run_dir / "tables" / "main_benchmark.csv", index=False)
    (run_dir / "tables" / "main_benchmark.md").write_text(dataframe_to_markdown(table_frame), encoding="utf-8")

    values = [
        metrics["primary_metrics"][f"recall@{k}"],
        metrics["primary_metrics"][f"ndcg@{k}"],
        metrics["secondary_metrics"]["catalog_coverage"],
        metrics["secondary_metrics"][f"long_tail_recall@{k}"],
    ]
    labels = [f"Recall@{k}", f"NDCG@{k}", "Coverage", "Long-tail"]
    plt.figure(figsize=(8, 4))
    plt.bar(labels, values, color=["#1f77b4", "#2ca02c", "#ff7f0e", "#d62728"])
    plt.ylim(0, max(1.0, max(values) * 1.2))
    plt.title(f"{metadata['model_name']} on {metadata['dataset_name']}")
    plt.tight_layout()
    plt.savefig(run_dir / "figures" / "benchmark.png", dpi=150)
    plt.close()


def train_experiment(paths: ProjectPaths, dataset_config: dict, model_config: dict, experiment_config: dict) -> Path:
    seed = int(experiment_config.get("seed", 42))
    seed_everything(seed)

    dataset = _ensure_dataset(paths, dataset_config)
    split = _ensure_split(paths, dataset, dataset_config, experiment_config)
    train_context = build_training_context(dataset, split)
    model = create_recommender(model_config)

    config_bundle = {
        "dataset": dataset_config,
        "model": model_config,
        "experiment": experiment_config,
        "resolved_paths": {
            "canonical_dir": str(paths.root / dataset_config["canonical_dir"]),
            "split_dir": str(split.path),
        },
    }

    registry = RunRegistry(paths)
    metadata, run_dir = registry.start(
        model_name=model_config["name"],
        dataset_name=dataset.dataset_name,
        dataset_version=dataset.dataset_version,
        split_id=split.split_id,
        seed=seed,
        config=config_bundle,
    )

    model.fit(train_context)
    k = int(experiment_config.get("eval_k", 10))
    partitions = experiment_config.get("evaluation_partitions", ["valid", "test"])

    partition_metrics: dict[str, dict[str, float]] = {}
    for partition in partitions:
        queries = train_context.build_queries(partition)
        if not queries:
            continue
        rankings = model.recommend_batch(queries, k=k)
        rankings_to_frame(partition, queries, rankings).to_parquet(run_dir / f"predictions_{partition}.parquet", index=False)
        partition_metrics[partition] = evaluate_rankings(train_context, queries, rankings, k=k)
        if partition == "test" and isinstance(model, CTMBRRecommender):
            export_ctmbr_explanations(
                model=model,
                queries=queries,
                rankings=rankings,
                run_dir=run_dir,
                limit=int(experiment_config.get("explanation_examples", 3)),
            )

    if not partition_metrics:
        raise ValueError("No evaluation partitions produced queries. Check the dataset split.")

    metrics_payload = _build_metrics_payload(partition_metrics, k)
    summary = _build_summary(model_config, dataset_config, metrics_payload, metadata.run_id)
    _write_run_tables_and_figures(run_dir, metadata.__dict__, metrics_payload, k)
    registry.finalize(
        metadata=metadata,
        run_dir=run_dir,
        metrics=metrics_payload,
        summary=summary,
        training_curves=model.artifact.training_curves,
    )
    logger.info("Artifacts written to %s", run_dir)
    return run_dir


def _rankings_from_frame(frame: pd.DataFrame) -> dict[str, list[Recommendation]]:
    rankings: dict[str, list[Recommendation]] = {}
    for query_id, group in frame.sort_values(["query_id", "rank"]).groupby("query_id"):
        rankings[str(query_id)] = [Recommendation(item_id=row.item_id, score=float(row.score)) for row in group.itertuples()]
    return rankings


def evaluate_existing_run(paths: ProjectPaths, run_dir: Path) -> dict:
    config = load_yaml_config(run_dir / "config.yaml")
    dataset_config = config["dataset"]
    experiment_config = config["experiment"]
    dataset = _ensure_dataset(paths, dataset_config)
    split = SplitArtifacts.load(Path(config["resolved_paths"]["split_dir"]))
    train_context: TrainingContext = build_training_context(dataset, split)
    k = int(experiment_config.get("eval_k", 10))

    partition_metrics: dict[str, dict[str, float]] = {}
    for prediction_path in sorted(run_dir.glob("predictions_*.parquet")):
        partition = prediction_path.stem.replace("predictions_", "")
        frame = pd.read_parquet(prediction_path)
        rankings = _rankings_from_frame(frame)
        queries = train_context.build_queries(partition)
        partition_metrics[partition] = evaluate_rankings(train_context, queries, rankings, k=k)

    metrics_payload = _build_metrics_payload(partition_metrics, k)
    write_json(run_dir / "metrics.json", metrics_payload)
    return metrics_payload
