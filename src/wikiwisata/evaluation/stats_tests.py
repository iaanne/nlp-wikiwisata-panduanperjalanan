"""Uji statistik untuk membandingkan dua run pada pertanyaan yang sama.

Semua fungsi bekerja pada daftar nilai per pertanyaan dengan urutan yang sama
untuk kedua run. Bootstrap memakai seed tetap agar hasil bisa diulang.
"""

from __future__ import annotations

import math
import random
from statistics import mean, stdev
from typing import Sequence


def summarize(values: Sequence[float]) -> dict[str, float]:
    """Rata-rata, simpangan baku sampel, dan jumlah nilai."""
    items = [float(value) for value in values]
    if not items:
        return {"n": 0.0, "mean": 0.0, "std": 0.0}
    return {
        "n": float(len(items)),
        "mean": round(mean(items), 6),
        "std": round(stdev(items), 6) if len(items) > 1 else 0.0,
    }


def paired_differences(
    baseline: Sequence[float], treatment: Sequence[float]
) -> list[float]:
    if len(baseline) != len(treatment):
        raise ValueError("Kedua run harus punya jumlah pertanyaan yang sama.")
    return [float(b) - float(t) for b, t in zip(baseline, treatment)]


def paired_bootstrap(
    baseline: Sequence[float],
    treatment: Sequence[float],
    iterations: int = 1000,
    confidence: float = 0.95,
    seed: int = 20261122,
) -> dict[str, float]:
    """Selisih rata-rata (baseline - treatment) dengan CI dan p-value dua sisi.

    p-value dihitung dari proporsi resampel yang selisihnya berlawanan arah
    dengan selisih observasi, yaitu uji bootstrap pasangan sederhana.
    """
    differences = paired_differences(baseline, treatment)
    if not differences:
        raise ValueError("Tidak ada pertanyaan untuk dibandingkan.")
    if iterations < 1:
        raise ValueError("iterations harus positif.")
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence harus di antara 0 dan 1.")

    observed = mean(differences)
    rng = random.Random(seed)
    size = len(differences)
    resampled = [
        mean(rng.choices(differences, k=size)) for _ in range(iterations)
    ]
    resampled.sort()
    tail = (1.0 - confidence) / 2.0
    low = resampled[min(int(tail * iterations), iterations - 1)]
    high = resampled[min(int(math.ceil((1.0 - tail) * iterations)), iterations - 1)]
    if observed >= 0:
        extreme = sum(1 for value in resampled if value <= 0)
    else:
        extreme = sum(1 for value in resampled if value >= 0)
    p_value = min(1.0, 2.0 * (extreme / iterations))
    return {
        "n": float(size),
        "mean_difference": round(observed, 6),
        "ci_low": round(low, 6),
        "ci_high": round(high, 6),
        "p_value": round(p_value, 6),
        "confidence": confidence,
        "iterations": float(iterations),
    }


def compare_runs(
    metric: str,
    baseline: Sequence[float],
    treatment: Sequence[float],
    **kwargs: float,
) -> dict[str, float | str]:
    """Ringkasan dua run plus uji bootstrap untuk satu metrik."""
    result: dict[str, float | str] = {
        "metric": metric,
        "baseline_mean": round(mean(baseline), 6) if baseline else 0.0,
        "treatment_mean": round(mean(treatment), 6) if treatment else 0.0,
    }
    result.update(paired_bootstrap(baseline, treatment, **kwargs))
    return result
