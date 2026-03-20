from __future__ import annotations

import logging
from pathlib import Path

from ctmbr.data.parsers import parse_hm_dataset, parse_instacart_dataset
from ctmbr.data.validators import validate_canonical_dataset
from ctmbr.paths import ProjectPaths

logger = logging.getLogger(__name__)


def prepare_dataset(paths: ProjectPaths, dataset_config: dict) -> Path:
    raw_dir = paths.root / dataset_config["raw_dir"]
    canonical_dir = paths.root / dataset_config["canonical_dir"]
    parser_name = dataset_config["parser"]

    if parser_name == "hm":
        dataset = parse_hm_dataset(
            raw_dir=raw_dir,
            dataset_name=dataset_config["name"],
            dataset_version=dataset_config["version"],
            source=dataset_config["source"],
            license_name=dataset_config["license"],
            canonical_dir=canonical_dir,
        )
    elif parser_name == "instacart":
        dataset = parse_instacart_dataset(
            raw_dir=raw_dir,
            dataset_name=dataset_config["name"],
            dataset_version=dataset_config["version"],
            source=dataset_config["source"],
            license_name=dataset_config["license"],
            canonical_dir=canonical_dir,
        )
    else:
        raise ValueError(f"Unsupported parser: {parser_name}")

    validation = validate_canonical_dataset(dataset)
    if not validation.valid:
        raise ValueError(f"Canonical dataset validation failed: {validation.errors}")

    dataset.save(canonical_dir)
    logger.info("Canonical dataset written to %s", canonical_dir)
    return canonical_dir
