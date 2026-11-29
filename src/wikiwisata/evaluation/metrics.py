"""Metrik evaluasi retrieval berbasis qrels bergradasi.

Semua fungsi menerima daftar ID hasil yang sudah terurut (peringkat 1 di
depan) dan qrels berisi skor relevansi 0, 1, atau 2. ID yang tidak tercatat
di qrels dianggap relevan 0, sesuai evaluasi *pooled*: hanya passage yang
pernah dinilai anotator yang punya label.
"""

from __future__ import annotations

import math
from typing import Iterable, Mapping, Sequence

RelevanceMap = Mapping[str, int]


def _relevance(graded: RelevanceMap, item_id: str) -> int:
    return int(graded.get(item_id, 0))


def _dcg(gains: Sequence[float]) -> float:
    return sum(gain / math.log2(rank + 2) for rank, gain in enumerate(gains))


def _gains(relevances: Iterable[int]) -> list[float]:
    return [2.0**relevance - 1 for relevance in relevances]


def precision_at_k(ranked_ids: Sequence[str], graded: RelevanceMap, k: int) -> float:
    """Proporsi hasil teratas yang relevan, dibagi k tetap."""
    if k <= 0:
        raise ValueError("k must be positive.")
    top = list(ranked_ids)[:k]
    if not top:
        return 0.0
    return sum(1 for item in top if _relevance(graded, item) > 0) / k


def recall_at_k(ranked_ids: Sequence[str], graded: RelevanceMap, k: int) -> float:
    """Proporsi passage relevan yang muncul di k hasil teratas."""
    if k <= 0:
        raise ValueError("k must be positive.")
    relevant = {item for item, relevance in graded.items() if relevance > 0}
    if not relevant:
        return 0.0
    return len(relevant & set(list(ranked_ids)[:k])) / len(relevant)


def reciprocal_rank(
    ranked_ids: Sequence[str], graded: RelevanceMap, k: int | None = None
) -> float:
    """1/peringkat hasil relevan pertama, 0 bila tidak ada di dalam k."""
    ranked = list(ranked_ids) if k is None else list(ranked_ids)[:k]
    for rank, item in enumerate(ranked, start=1):
        if _relevance(graded, item) > 0:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(ranked_ids: Sequence[str], graded: RelevanceMap, k: int) -> float:
    """nDCG dengan gain eksponensial 2^rel - 1, IDCG dihitung dari qrels."""
    if k <= 0:
        raise ValueError("k must be positive.")
    gains = _gains(_relevance(graded, item) for item in list(ranked_ids)[:k])
    ideal = sorted(
        _gains(relevance for relevance in graded.values() if relevance > 0),
        reverse=True,
    )[:k]
    ideal_dcg = _dcg(ideal)
    if ideal_dcg == 0.0:
        return 0.0
    return _dcg(gains) / ideal_dcg


def evaluate_query(
    ranked_ids: Sequence[str], graded: RelevanceMap, ks: Sequence[int] = (5, 10)
) -> dict[str, float]:
    """Semua metrik retrieval untuk satu pertanyaan."""
    scores: dict[str, float] = {
        "mrr": reciprocal_rank(ranked_ids, graded, k=max(ks)),
    }
    for k in ks:
        scores[f"precision@{k}"] = precision_at_k(ranked_ids, graded, k)
        scores[f"recall@{k}"] = recall_at_k(ranked_ids, graded, k)
        scores[f"ndcg@{k}"] = ndcg_at_k(ranked_ids, graded, k)
    return scores


def mean(values: Iterable[float]) -> float:
    items = list(values)
    if not items:
        return 0.0
    return sum(items) / len(items)
