from __future__ import annotations

import argparse
import logging
from pathlib import Path

from ctmbr.config import load_named_config
from ctmbr.logging import configure_logging
from ctmbr.paths import get_project_paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ctmbr", description="CTMBR Article Workbench")
    parser.add_argument("--log-level", default="INFO")

    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare_data = subparsers.add_parser("prepare-data", help="Parse raw data into canonical format.")
    prepare_data.add_argument("--dataset", required=True, help="Dataset config name.")

    train = subparsers.add_parser("train", help="Train and evaluate a model.")
    train.add_argument("--dataset", required=True, help="Dataset config name.")
    train.add_argument("--model", required=True, help="Model config name.")
    train.add_argument("--experiment", default="default", help="Experiment config name.")

    evaluate = subparsers.add_parser("evaluate", help="Re-run evaluation for an existing run.")
    evaluate.add_argument("--run-dir", required=True, help="Path to an existing run directory.")

    export = subparsers.add_parser("export-paper", help="Aggregate run artifacts into paper-ready outputs.")
    export.add_argument("--dataset", help="Optional dataset filter.")

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    configure_logging(getattr(logging, args.log_level.upper(), logging.INFO))
    paths = get_project_paths(Path.cwd())

    if args.command == "prepare-data":
        from ctmbr.data.pipeline import prepare_dataset

        dataset_config = load_named_config("datasets", args.dataset, paths.root)
        prepare_dataset(paths, dataset_config)
        return

    if args.command == "train":
        from ctmbr.training.runner import train_experiment

        dataset_config = load_named_config("datasets", args.dataset, paths.root)
        model_config = load_named_config("models", args.model, paths.root)
        experiment_config = load_named_config("experiments", args.experiment, paths.root)
        train_experiment(paths, dataset_config, model_config, experiment_config)
        return

    if args.command == "evaluate":
        from ctmbr.training.runner import evaluate_existing_run

        evaluate_existing_run(paths, Path(args.run_dir))
        return

    if args.command == "export-paper":
        from ctmbr.export.paper import export_paper_artifacts

        export_paper_artifacts(paths, dataset_name=args.dataset)
        return

    parser.error(f"Unsupported command: {args.command}")
