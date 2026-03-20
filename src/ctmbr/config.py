from __future__ import annotations

from pathlib import Path
from typing import Any

from ctmbr.paths import get_project_paths
from ctmbr.utils.io import read_yaml


def resolve_config_path(kind: str, name: str, root: Path | None = None) -> Path:
    project_paths = get_project_paths(root)
    candidate = project_paths.configs / kind / f"{name}.yaml"
    if not candidate.exists():
        raise FileNotFoundError(f"Configuration not found: {candidate}")
    return candidate


def load_named_config(kind: str, name: str, root: Path | None = None) -> dict[str, Any]:
    return read_yaml(resolve_config_path(kind, name, root))


def load_yaml_config(path: Path) -> dict[str, Any]:
    return read_yaml(path)
