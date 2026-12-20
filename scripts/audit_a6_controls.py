"""Audit kontrol A6 historis tanpa inferensi atau pemilihan hasil dari locked test."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml

from wikiwisata.experiments.manifest import canonical_json, sha256_file, sha256_text

ROOT = Path(__file__).resolve().parents[1]


def differences(left: dict, right: dict, prefix: str = "") -> dict:
    result = {}
    for key in sorted(left.keys() | right.keys()):
        path = f"{prefix}.{key}" if prefix else key
        if key not in left or key not in right:
            result[path] = [left.get(key, "<missing>"), right.get(key, "<missing>")]
        elif isinstance(left[key], dict) and isinstance(right[key], dict):
            result.update(differences(left[key], right[key], path))
        elif left[key] != right[key]:
            result[path] = [left[key], right[key]]
    return result


def read_run(path: Path) -> dict:
    manifest = json.loads((path / "manifest.json").read_text())
    config = yaml.safe_load((path / "config.resolved.yaml").read_text())
    rows = [json.loads(line) for line in (path / "outputs.jsonl").read_text().splitlines()]
    if sha256_text(canonical_json(config)) != manifest["config_hash"]:
        raise ValueError(f"Hash config berbeda: {path.name}")
    ids = [row["id"] for row in rows]
    if len(set(ids)) != len(ids) or any(r["seed"] != manifest["seed"] for r in rows):
        raise ValueError(f"Identitas output berbeda: {path.name}")
    return {"run": path.name, "manifest": manifest, "config": config, "ids": ids,
            "source_hashes": {name: sha256_file(path / name) for name in
                              ("manifest.json", "config.resolved.yaml", "outputs.jsonl")}}


def compare(fixed: dict, adaptive: dict) -> dict:
    delta = differences(fixed["config"], adaptive["config"])
    operational = {k: v for k, v in delta.items() if k not in {"id", "name"}}
    controls = {key: fixed["manifest"].get(key) == adaptive["manifest"].get(key) for key in
                ("model", "prompt_hashes", "split", "split_hash", "seed", "decoding", "index_hash")}
    controls["question_ids_ordered"] = fixed["ids"] == adaptive["ids"]
    return {"fixed": fixed["run"], "adaptive": adaptive["run"],
            "split": fixed["manifest"]["split"], "seed": fixed["manifest"]["seed"],
            "items": len(fixed["ids"]), "controls": controls, "config_differences": delta,
            "only_planner_enabled_differs": all(controls.values()) and operational == {
                "planner.enabled": [False, True]},
            "source_hashes": {fixed["run"]: fixed["source_hashes"],
                              adaptive["run"]: adaptive["source_hashes"]}}


def audit(runs: Path) -> dict:
    fixed = [read_run(p) for p in sorted(runs.glob("A6-FIXED-*"))
             if (p / "outputs.jsonl").exists()]
    adaptive = [read_run(p) for p in sorted(runs.glob("B4-*"))
                if (p / "outputs.jsonl").exists() and (p / "config.resolved.yaml").exists()]
    pairs = []
    for one in fixed:
        for two in adaptive:
            if all(one["manifest"][k] == two["manifest"][k] for k in ("model", "split", "seed")):
                pairs.append(compare(one, two))
    return {"scope": "mechanical controls audit; all matching historical candidates, no quality selection",
            "pairs": pairs, "pairs_count": len(pairs),
            "only_planner_enabled_differs_count": sum(p["only_planner_enabled_differs"] for p in pairs),
            "limitation": "Config matching does not prove full fixed-vs-adaptive policy design, factual "
                          "quality, conflict slice coverage, or historical code identity. No run is selected."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = audit(ROOT / "artifacts/ian/runs")
    content = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.out.exists() and args.out.read_text() != content:
        raise ValueError("Output berbeda sudah ada; pilih path baru")
    args.out.write_text(content)
    print(json.dumps({k: result[k] for k in ("pairs_count", "only_planner_enabled_differs_count")}))


if __name__ == "__main__":
    main()
