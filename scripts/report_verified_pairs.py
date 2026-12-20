"""Compare named historical A3/A7 pairs with manifest controls and v2 metrics."""

import argparse
import json
import statistics
from pathlib import Path

import yaml

from wikiwisata.evaluation.answer_metrics import load_jsonl
from wikiwisata.experiments.config import flatten
from wikiwisata.experiments.manifest import canonical_json, sha256_file, sha256_text
from wikiwisata.experiments.pipeline import _p95

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "artifacts/ian/runs"
SERIES = {
    "A3_dev_15B": (
        (
            ("B4-NOVERIFY-dev-13-20261129T160157Z", "B4-dev-13-20261129T143245Z"),
            ("B4-NOVERIFY-dev-14-20261129T160620Z", "B4-dev-14-20261129T153819Z"),
            ("B4-NOVERIFY-dev-15-20261129T161037Z", "B4-dev-15-20261129T155039Z"),
        ),
        {"verification.enabled"},
    ),
    "A7_test_7B": (
        (
            ("A7-2K-test-13-20261208T061641Z", "A7-6K-test-13-20261208T114744Z"),
            ("A7-2K-test-14-20261208T174240Z", "A7-6K-test-14-20261208T223056Z"),
            ("A7-2K-test-15-20261208T185722Z", "A7-6K-test-15-20261209T001735Z"),
        ),
        {"budget.max_context_tokens", "budget.num_ctx"},
    ),
}
FIELDS = ("answerable_answered", "false_refusal", "false_answer", "parse_failures",
          "correct_abstain", "evidence_recall", "citation_precision", "correct_answer",
          "temporal_verdict_accuracy", "answer_correctness", "temporal_correctness")


def read_run(name):
    directory = RUNS / name
    config_path = directory / "config.resolved.yaml"
    manifest_path = directory / "manifest.json"
    outputs_path = directory / "outputs.jsonl"
    sidecar_path = directory / "answer_metrics.v2.json"
    config = yaml.safe_load(config_path.read_text())
    manifest = json.loads(manifest_path.read_text())
    sidecar = json.loads(sidecar_path.read_text())
    if sha256_text(canonical_json(config)) != manifest["config_hash"]:
        raise ValueError(f"Config hash mismatch for {name}")
    for path, digest in sidecar["provenance"].items():
        if sha256_file(ROOT / path) != digest:
            raise ValueError(f"Source hash mismatch for {path}")
    rows = load_jsonl(outputs_path)
    ids = [row["id"] for row in rows]
    if len(ids) != len(set(ids)) or len(ids) != sidecar["items"]:
        raise ValueError(f"Output cardinality mismatch for {name}")
    manifest_item_ids = [row["id"] for row in manifest["per_item"]]
    if ids != manifest_item_ids:
        raise ValueError(f"Output/manifest item ID mismatch for {name}")
    metrics = {field: sidecar["overall"][field] for field in FIELDS}
    metrics["generation_p95_ms_legacy"] = _p95([o["latency_ms"] for o in rows])
    metrics["prompt_tokens_legacy"] = sum(o["prompt_tokens"] for o in rows)
    return {
        "run": name, "config": config, "manifest": manifest, "ids": ids, "metrics": metrics,
        "sha256": {p.name: sha256_file(p) for p in (config_path, manifest_path,
                                                   outputs_path, sidecar_path)},
    }


def compare(names, allowed):
    a, b = [read_run(name) for name in names]
    for key in ("seed", "split", "split_hash", "prompt_hashes", "index_hash", "adapter_hash"):
        if a["manifest"][key] != b["manifest"][key]:
            raise ValueError(f"{names}: manifest mismatch on {key}")
    if a["ids"] != b["ids"]:
        raise ValueError(f"{names}: question order mismatch")
    left, right = [flatten(run["config"]) for run in (a, b)]
    changes = {key: [left.get(key), right.get(key)] for key in left.keys() | right.keys()
               if left.get(key) != right.get(key) and key not in {"id", "name", "parent"}}
    if set(changes) != allowed:
        raise ValueError(f"{names}: unexpected behavioral config changes {changes}")
    return {
        "seed": a["manifest"]["seed"], "items_per_arm": len(a["ids"]), "changes": changes,
        "arms": [{k: run[k] for k in ("run", "metrics", "sha256")} for run in (a, b)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = {}
    for name, (pairs, allowed) in SERIES.items():
        per_seed = [compare(pair, allowed) for pair in pairs]
        aggregated = []
        for arm in range(2):
            summary = {}
            for key in per_seed[0]["arms"][arm]["metrics"]:
                values = [row["arms"][arm]["metrics"][key] for row in per_seed]
                summary[key] = None if any(v is None for v in values) else {
                    "mean": statistics.mean(values), "sample_sd": statistics.stdev(values),
                }
            aggregated.append(summary)
        report[name] = {"pairs": per_seed, "aggregate_by_arm": aggregated}
    with args.out.open("x") as handle:
        handle.write(json.dumps(report, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
