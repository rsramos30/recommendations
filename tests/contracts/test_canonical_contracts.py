from pathlib import Path

from ctmbr.config import load_named_config
from ctmbr.data.canonical import CanonicalDataset
from ctmbr.data.pipeline import prepare_dataset
from ctmbr.data.validators import validate_canonical_dataset
from ctmbr.paths import ProjectPaths


def test_hm_sample_matches_canonical_contract():
    root = Path(__file__).resolve().parents[2]
    paths = ProjectPaths(root=root)
    dataset_config = load_named_config("datasets", "hm_sample", root)
    canonical_dir = root / dataset_config["canonical_dir"]
    if not (canonical_dir / "dataset_manifest.json").exists():
        prepare_dataset(paths, dataset_config)

    dataset = CanonicalDataset.load(canonical_dir)
    validation = validate_canonical_dataset(dataset)

    assert validation.valid, validation.errors
    assert set(dataset.manifest["row_counts"]) == {"users", "items", "baskets", "basket_items"}
    assert dataset.manifest["row_counts"]["users"] > 0
    assert dataset.manifest["row_counts"]["items"] > 0
