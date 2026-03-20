from __future__ import annotations

import logging
import subprocess
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd

from ctmbr.paths import ProjectPaths
from ctmbr.utils.io import ensure_dir, write_json, write_yaml

logger = logging.getLogger(__name__)


def utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def get_commit_hash(project_root: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=project_root,
            check=True,
            capture_output=True,
            text=True,
        )
    except Exception:
        return "nogit"
    return result.stdout.strip()


def generate_run_id(model_name: str, dataset_name: str) -> str:
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    return f"{stamp}-{dataset_name}-{model_name}-{uuid4().hex[:8]}"


@dataclass
class RunMetadata:
    run_id: str
    model_name: str
    dataset_name: str
    dataset_version: str
    split_id: str
    seed: int
    commit_hash: str
    started_at: str
    finished_at: str | None
    status: str


class RunRegistry:
    def __init__(self, paths: ProjectPaths):
        self.paths = paths

    def start(
        self,
        model_name: str,
        dataset_name: str,
        dataset_version: str,
        split_id: str,
        seed: int,
        config: dict,
    ) -> tuple[RunMetadata, Path]:
        run_id = generate_run_id(model_name, dataset_name)
        run_dir = ensure_dir(self.paths.runs / run_id)
        for directory in ("checkpoints", "explanations", "tables", "figures"):
            ensure_dir(run_dir / directory)
        metadata = RunMetadata(
            run_id=run_id,
            model_name=model_name,
            dataset_name=dataset_name,
            dataset_version=dataset_version,
            split_id=split_id,
            seed=seed,
            commit_hash=get_commit_hash(self.paths.root),
            started_at=utc_now(),
            finished_at=None,
            status="running",
        )
        write_yaml(run_dir / "config.yaml", config)
        write_json(run_dir / "metadata.json", asdict(metadata))
        logger.info("Run started: %s", run_id)
        return metadata, run_dir

    def finalize(
        self,
        metadata: RunMetadata,
        run_dir: Path,
        metrics: dict,
        summary: str,
        training_curves: dict | None = None,
        status: str = "completed",
    ) -> None:
        metadata.finished_at = utc_now()
        metadata.status = status
        write_json(run_dir / "metadata.json", asdict(metadata))
        write_json(run_dir / "metrics.json", metrics)
        rows = []
        for group_name, group_metrics in metrics.items():
            if isinstance(group_metrics, dict):
                for metric_name, value in group_metrics.items():
                    if isinstance(value, (int, float)):
                        rows.append(
                            {
                                "group": group_name,
                                "metric_name": metric_name,
                                "metric_value": value,
                            }
                        )
        pd.DataFrame(rows).to_csv(run_dir / "metrics.csv", index=False)
        write_json(run_dir / "training_curves.json", training_curves or {})
        (run_dir / "summary.md").write_text(summary, encoding="utf-8")
        logger.info("Run finished: %s", metadata.run_id)
