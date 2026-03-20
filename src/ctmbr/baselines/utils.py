from __future__ import annotations

import numpy as np

from ctmbr.evaluation.pipeline import Recommendation


def top_k_recommendations(item_ids: list[str], scores: np.ndarray, k: int) -> list[Recommendation]:
    if len(item_ids) == 0:
        return []
    k = min(k, len(item_ids))
    indices = np.argpartition(scores, -k)[-k:]
    indices = indices[np.argsort(scores[indices])[::-1]]
    return [Recommendation(item_id=item_ids[index], score=float(scores[index])) for index in indices]
