from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from ctmbr.paths import ProjectPaths
from ctmbr.utils.io import ensure_dir
from ctmbr.utils.tabular import dataframe_to_markdown


def _load_run_rows(runs_root: Path) -> list[dict]:
    rows = []
    for run_dir in sorted(runs_root.iterdir()) if runs_root.exists() else []:
        if not run_dir.is_dir():
            continue
        metadata_path = run_dir / "metadata.json"
        metrics_path = run_dir / "metrics.json"
        if not metadata_path.exists() or not metrics_path.exists():
            continue
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
        row = {
            "run_id": metadata["run_id"],
            "dataset": metadata["dataset_name"],
            "model": metadata["model_name"],
            "recall@10": metrics["primary_metrics"].get("recall@10", 0.0),
            "ndcg@10": metrics["primary_metrics"].get("ndcg@10", 0.0),
            "catalog_coverage": metrics["secondary_metrics"].get("catalog_coverage", 0.0),
            "long_tail_recall@10": metrics["secondary_metrics"].get("long_tail_recall@10", 0.0),
            "calibration_error": metrics["secondary_metrics"].get("calibration_error", 0.0),
            "notes": metadata.get("status", "completed"),
        }
        rows.append(row)
    return rows


def _write_markdown_summary(path: Path, title: str, description: str, interpretation: str, limitations: str) -> None:
    path.write_text(
        "\n".join(
            [
                f"# {title}",
                "",
                "## O que mostra",
                "",
                description,
                "",
                "## Por que importa",
                "",
                interpretation,
                "",
                "## Limitações",
                "",
                limitations,
            ]
        ),
        encoding="utf-8",
    )


def export_paper_artifacts(paths: ProjectPaths, dataset_name: str | None = None) -> dict[str, Path]:
    rows = _load_run_rows(paths.runs)
    if dataset_name:
        rows = [row for row in rows if row["dataset"] == dataset_name]
    if not rows:
        raise ValueError("No completed runs found for export.")

    output_tables = ensure_dir(paths.tables)
    output_figures = ensure_dir(paths.figures)
    output_summaries = ensure_dir(paths.summaries)
    paper_tables = ensure_dir(paths.paper / "tables")
    paper_figures = ensure_dir(paths.paper / "figures")

    benchmark = pd.DataFrame(rows).sort_values(["dataset", "recall@10", "ndcg@10"], ascending=[True, False, False])
    benchmark_csv = output_tables / "main_benchmark.csv"
    benchmark_md = output_tables / "main_benchmark.md"
    paper_benchmark_csv = paper_tables / "main_benchmark.csv"
    paper_benchmark_md = paper_tables / "main_benchmark.md"
    benchmark.to_csv(benchmark_csv, index=False)
    benchmark_md.write_text(dataframe_to_markdown(benchmark), encoding="utf-8")
    benchmark.to_csv(paper_benchmark_csv, index=False)
    paper_benchmark_md.write_text(dataframe_to_markdown(benchmark), encoding="utf-8")

    plt.figure(figsize=(10, 4.5))
    x_positions = range(len(benchmark))
    plt.bar(x_positions, benchmark["recall@10"], color="#1f77b4", label="Recall@10")
    plt.plot(x_positions, benchmark["ndcg@10"], color="#d62728", marker="o", label="NDCG@10")
    plt.xticks(list(x_positions), [f"{row.dataset}\n{row.model}" for row in benchmark.itertuples()], rotation=20, ha="right")
    plt.ylabel("Score")
    plt.title("CTMBR Benchmark Comparison")
    plt.legend()
    plt.tight_layout()
    benchmark_figure = output_figures / "benchmark_comparison.png"
    plt.savefig(benchmark_figure, dpi=150)
    plt.savefig(paper_figures / "benchmark_comparison.png", dpi=150)
    plt.close()

    _write_markdown_summary(
        output_summaries / "benchmark_comparison.md",
        title="Main Benchmark",
        description="Tabela e figura comparando runs concluídos no protocolo cronológico.",
        interpretation="O artefato ajuda a decidir quais modelos entram na tabela principal do artigo com rastreabilidade até cada run.",
        limitations="Os resultados dependem dos runs já executados; ablações e validação externa exigem rodar variantes adicionais.",
    )

    ctmbr_rows = benchmark[benchmark["model"].str.contains("ctmbr", case=False, na=False)].copy()
    ablation_outputs: dict[str, Path] = {
        "main_benchmark_csv": benchmark_csv,
        "main_benchmark_md": benchmark_md,
        "benchmark_figure": benchmark_figure,
    }

    if len(ctmbr_rows) >= 2:
        best_recall = ctmbr_rows["recall@10"].max()
        ablation = ctmbr_rows.assign(delta_vs_full=lambda frame: frame["recall@10"] - best_recall)[
            ["model", "recall@10", "ndcg@10", "delta_vs_full", "notes"]
        ].rename(columns={"model": "variant"})
        ablation_csv = output_tables / "ablation.csv"
        ablation_md = output_tables / "ablation.md"
        paper_ablation_csv = paper_tables / "ablation.csv"
        paper_ablation_md = paper_tables / "ablation.md"
        ablation.to_csv(ablation_csv, index=False)
        ablation_md.write_text(dataframe_to_markdown(ablation), encoding="utf-8")
        ablation.to_csv(paper_ablation_csv, index=False)
        paper_ablation_md.write_text(dataframe_to_markdown(ablation), encoding="utf-8")
        _write_markdown_summary(
            output_summaries / "ablation.md",
            title="CTMBR Ablation",
            description="Comparação entre variantes CTMBR registradas.",
            interpretation="Mostra o efeito incremental dos módulos estruturais, temporais, multimodais e de debiasing quando houver runs suficientes.",
            limitations="A tabela só é informativa quando as variantes usam o mesmo dataset e split.",
        )
        ablation_outputs["ablation_csv"] = ablation_csv
        ablation_outputs["ablation_md"] = ablation_md

    return ablation_outputs
