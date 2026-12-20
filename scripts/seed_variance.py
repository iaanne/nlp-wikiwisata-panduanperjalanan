"""Ringkas variasi metrik antar seed untuk satu set konfigurasi dev."""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev
from typing import Any

RUN_PATTERN = re.compile(r"^(?P<config>.+)-dev-(?P<seed>\d+)-(?P<stamp>.+)$")
METRICS = (
    "answered",
    "abstain",
    "false_refusal",
    "false_answer",
    "evidence_recall",
    "citation_precision",
    "claim_support_rate",
)
SLICES = ("all", "easy", "multi_hop", "no_evidence")


def load_runs(runs_dir: Path) -> dict[tuple[str, int], dict[str, Any]]:
    """Ambil run dev terbaru per pasangan config dan seed."""
    selected: dict[tuple[str, int], tuple[str, dict[str, Any]]] = {}
    for path in sorted(runs_dir.glob("*-dev-*")):
        match = RUN_PATTERN.match(path.name)
        if not match:
            continue
        metrics_path = path / "answer_metrics.v2.json"
        if not metrics_path.exists():
            metrics_path = path / "answer_metrics.json"
        if not metrics_path.exists():
            continue
        key = (match.group("config"), int(match.group("seed")))
        stamp = match.group("stamp")
        if key not in selected or stamp > selected[key][0]:
            selected[key] = (stamp, json.loads(metrics_path.read_text(encoding="utf-8")))
    return {key: data for key, (_, data) in selected.items()}


def _values(data: dict[str, Any], slice_name: str, metric: str) -> float | None:
    block = data["overall"] if slice_name == "all" else data["per_slice"].get(slice_name)
    if not block:
        return None
    value = block.get(metric)
    if value is None:
        return None
    return float(value)


def summarize(runs: dict[tuple[str, int], dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], list[tuple[int, dict[str, Any]]]] = defaultdict(list)
    for (config, seed), data in runs.items():
        grouped[(config, "all")].append((seed, data))
        for slice_name in data["per_slice"]:
            grouped[(config, slice_name)].append((seed, data))

    rows: list[dict[str, Any]] = []
    for (config, slice_name), items in sorted(grouped.items()):
        seeds = sorted(seed for seed, _ in items)
        for metric in METRICS:
            values = [
                value
                for value in (_values(data, slice_name, metric) for _, data in items)
                if value is not None
            ]
            if not values:
                continue
            rows.append(
                {
                    "config": config,
                    "slice": slice_name,
                    "metric": metric,
                    "seeds": len(seeds),
                    "seed_list": " ".join(str(seed) for seed in seeds),
                    "mean": round(mean(values), 4),
                    "std": round(stdev(values), 4) if len(values) > 1 else 0.0,
                    "min": round(min(values), 4),
                    "max": round(max(values), 4),
                }
            )
    return rows


def write_csv(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "config",
        "slice",
        "metric",
        "seeds",
        "seed_list",
        "mean",
        "std",
        "min",
        "max",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--configs", nargs="+", default=["B0", "B1", "B2", "B3", "B4"])
    args = parser.parse_args(argv)

    runs = {
        key: data for key, data in load_runs(args.runs).items() if key[0] in args.configs
    }
    if not runs:
        print("Tidak ada run dev dengan answer_metrics.json")
        return 1

    rows = summarize(runs)
    write_csv(rows, args.out)

    counts: dict[str, set[int]] = defaultdict(set)
    for config, seed in runs:
        counts[config].add(seed)
    print(f"Config: {', '.join(f'{c}={len(s)} seed' for c, s in sorted(counts.items()))}")
    print(f"Ditulis ke {args.out} ({len(rows)} baris)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
