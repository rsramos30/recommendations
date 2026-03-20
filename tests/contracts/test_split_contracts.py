from pathlib import Path

from ctmbr.config import load_named_config
from ctmbr.data.canonical import CanonicalDataset
from ctmbr.data.pipeline import prepare_dataset
from ctmbr.data.splits import generate_chronological_split
from ctmbr.paths import ProjectPaths


def test_chronological_split_is_deterministic(tmp_path):
    root = Path(__file__).resolve().parents[2]
    paths = ProjectPaths(root=root)
    dataset_config = load_named_config("datasets", "hm_sample", root)
    canonical_dir = root / dataset_config["canonical_dir"]
    if not (canonical_dir / "dataset_manifest.json").exists():
        prepare_dataset(paths, dataset_config)
    dataset = CanonicalDataset.load(canonical_dir)

    split_one = generate_chronological_split(dataset, tmp_path / "split_one", seed=42)
    split_two = generate_chronological_split(dataset, tmp_path / "split_two", seed=42)

    assert split_one.basket_partitions.equals(split_two.basket_partitions)
    assert split_one.queries.equals(split_two.queries)
