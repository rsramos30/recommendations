from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from ctmbr.models.ctmbr import CTMBRRecommender
from ctmbr.training.context import EvaluationQuery


def export_ctmbr_explanations(
    model: CTMBRRecommender,
    queries: list[EvaluationQuery],
    rankings: dict[str, list],
    run_dir: Path,
    limit: int = 3,
) -> list[Path]:
    output_dir = run_dir / "explanations"
    output_dir.mkdir(parents=True, exist_ok=True)
    written_paths: list[Path] = []
    summary_rows = []

    for query in queries[:limit]:
        recommendations = rankings.get(query.query_id, [])
        if not recommendations:
            continue
        top_item_id = recommendations[0].item_id
        explanation = model.explain(query, top_item_id)
        payload = {
            "user_id": explanation.user_id,
            "item_id": explanation.item_id,
            "score": explanation.score,
            "components": explanation.components,
            "support_items": explanation.support_items,
            "counterfactual": explanation.counterfactual,
        }
        json_path = output_dir / f"{query.query_id}.json"
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        md_path = output_dir / f"{query.query_id}.md"
        md_path.write_text(
            "\n".join(
                [
                    f"# Explanation for {query.query_id}",
                    "",
                    f"- user_id: `{explanation.user_id}`",
                    f"- recommended_item: `{explanation.item_id}`",
                    f"- score: `{explanation.score:.4f}`",
                    "",
                    "## Components",
                    "",
                    *(f"- {name}: `{value:.4f}`" for name, value in explanation.components.items()),
                    "",
                    "## Support Items",
                    "",
                    *(
                        f"- `{row['history_item_id']}` contribution=`{row['contribution']:.4f}` structural=`{row['structural']:.4f}` temporal=`{row['temporal']:.4f}` multimodal=`{row['multimodal']:.4f}`"
                        for row in explanation.support_items
                    ),
                    "",
                    "## Counterfactual",
                    "",
                    f"- removed_item_id: `{explanation.counterfactual['removed_item_id']}`",
                    f"- score_drop: `{explanation.counterfactual['score_drop']:.4f}`",
                    f"- counterfactual_score: `{explanation.counterfactual['counterfactual_score']:.4f}`",
                ]
            ),
            encoding="utf-8",
        )
        written_paths.extend([json_path, md_path])
        summary_rows.append(
            {
                "query_id": query.query_id,
                "user_id": explanation.user_id,
                "item_id": explanation.item_id,
                "score": explanation.score,
                "removed_item_id": explanation.counterfactual["removed_item_id"],
                "score_drop": explanation.counterfactual["score_drop"],
            }
        )

    if summary_rows:
        pd.DataFrame(summary_rows).to_csv(output_dir / "summary.csv", index=False)
        written_paths.append(output_dir / "summary.csv")
    return written_paths
