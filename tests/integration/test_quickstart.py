from pathlib import Path

from ctmbr.config import load_named_config
from ctmbr.export.paper import export_paper_artifacts
from ctmbr.paths import ProjectPaths
from ctmbr.training.runner import train_experiment


def test_quickstart_smoke_flow_runs_end_to_end():
    root = Path(__file__).resolve().parents[2]
    paths = ProjectPaths(root=root)
    dataset_config = load_named_config("datasets", "hm_sample", root)
    model_config = load_named_config("models", "popularity", root)
    experiment_config = load_named_config("experiments", "default", root)

    run_dir = train_experiment(paths, dataset_config, model_config, experiment_config)
    exported = export_paper_artifacts(paths, dataset_name="hm_sample")

    assert (run_dir / "metadata.json").exists()
    assert (run_dir / "metrics.json").exists()
    assert (run_dir / "summary.md").exists()
    assert (run_dir / "predictions_test.parquet").exists()
    assert exported["main_benchmark_csv"].exists()
    assert exported["benchmark_figure"].exists()
