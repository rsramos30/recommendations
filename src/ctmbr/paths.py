from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectPaths:
    root: Path

    @property
    def configs(self) -> Path:
        return self.root / "configs"

    @property
    def data(self) -> Path:
        return self.root / "data"

    @property
    def raw_data(self) -> Path:
        return self.data / "raw"

    @property
    def canonical_data(self) -> Path:
        return self.data / "canonical"

    @property
    def splits(self) -> Path:
        return self.data / "splits"

    @property
    def outputs(self) -> Path:
        return self.root / "outputs"

    @property
    def runs(self) -> Path:
        return self.outputs / "runs"

    @property
    def figures(self) -> Path:
        return self.outputs / "figures"

    @property
    def tables(self) -> Path:
        return self.outputs / "tables"

    @property
    def summaries(self) -> Path:
        return self.outputs / "summaries"

    @property
    def paper(self) -> Path:
        return self.root / "paper"


def discover_project_root(start: Path | None = None) -> Path:
    current = (start or Path.cwd()).resolve()
    candidates = [current, *current.parents]
    for candidate in candidates:
        if (candidate / "README.md").exists() and (candidate / "specs").exists():
            return candidate
    return current


def get_project_paths(start: Path | None = None) -> ProjectPaths:
    return ProjectPaths(root=discover_project_root(start))
