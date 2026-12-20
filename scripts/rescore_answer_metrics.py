"""Rehitung metrik verdict v2 dari raw output; artefak historis tidak ditimpa."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from wikiwisata.evaluation.answer_metrics import evaluate, load_jsonl
from wikiwisata.experiments.manifest import sha256_file

ROOT = Path(__file__).resolve().parents[1]
# Pasangan eksplisit saja: jangan menebak qrels dari nama konfigurasi.
SPLITS = {
    "dev": ("data/benchmark/questions_dev.jsonl", "data/benchmark/qrels_dev.jsonl"),
    "test": ("data/benchmark/test.jsonl", "data/benchmark/qrels_test.adjudicated.jsonl"),
    "paired_pilot": ("artifacts/ian/eval/qwen3_4b_gpu_smoke_test_subset.jsonl",
                     "data/benchmark/qrels_test.adjudicated.jsonl"),
    "gpu_smoke": ("artifacts/ian/eval/qwen3_4b_gpu_smoke_test_subset.jsonl",
                  "data/benchmark/qrels_test.adjudicated.jsonl"),
}
EVIDENCE_METRICS = ("evidence_recall", "must_recall", "citation_precision",
                    "citation_recall", "claim_support_rate")


def rescore(run: Path) -> dict:
    old = json.loads((run / "answer_metrics.json").read_text())
    record = {"run": run.name, "historical_metric_schema": old.get("metric_schema_version", 1),
              "warning": "correct_answer/temporal_accuracy v1 bukan kebenaran fakta; FR/FA v1 termasuk parse gagal."}
    manifest_path = run / "manifest.json"
    if not manifest_path.exists() or not (run / "outputs.jsonl").exists():
        return {**record, "status": "skipped", "reason": "manifest atau raw output tidak tersedia"}
    manifest = json.loads(manifest_path.read_text())
    record["model"] = manifest.get("model")
    record["split"] = manifest.get("split")
    if manifest.get("dry_run") or manifest.get("split") not in SPLITS:
        return {**record, "status": "skipped", "reason": "split belum dipetakan atau dry run"}
    questions, qrels = [ROOT / p for p in SPLITS[manifest["split"]]]
    if manifest.get("split_hash") != sha256_file(questions):
        return {**record, "status": "skipped", "reason": "hash split tidak cocok dengan sumber saat ini"}
    outputs = load_jsonl(run / "outputs.jsonl")
    if [r["id"] for r in outputs] != [r["id"] for r in load_jsonl(questions)]:
        return {**record, "status": "skipped", "reason": "anggota/urutan output tidak sama dengan split penuh"}
    new = evaluate(run, qrels, questions)
    if old["items"] != new["items"]:
        raise ValueError(f"Jumlah item metrik historis berbeda: {run}")
    # Qrels tidak tercatat di manifest lama. Syarat minimal: seluruh metrik evidence lama
    # harus tereproduksi sebelum menyebut sidecar sebagai pengganti yang sebanding.
    if any(old["overall"].get(k) != new["overall"][k] for k in EVIDENCE_METRICS):
        return {**record, "status": "skipped", "reason": "qrels sekarang tidak mereproduksi seluruh metrik evidence historis"}
    new["provenance"] = {str(p.relative_to(ROOT)): sha256_file(p) for p in
                          (run / "outputs.jsonl", run / "answer_metrics.json", questions, qrels)}
    destination = run / "answer_metrics.v2.json"
    text = json.dumps(new, ensure_ascii=False, indent=2) + "\n"
    if destination.exists() and destination.read_text() != text:
        raise ValueError(f"Sidecar berbeda sudah ada, tidak ditimpa: {destination}")
    if not destination.exists():
        destination.write_text(text)
    return {**record, "status": "rescored", "items": new["items"],
            "sidecar": str(destination.relative_to(ROOT))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=ROOT / "artifacts/ian/runs")
    parser.add_argument("--inventory", type=Path, required=True)
    args = parser.parse_args()
    records = [rescore(p.parent) for p in sorted(args.runs.glob("*/answer_metrics.json"))]
    result = {"counts": dict(Counter(r["status"] for r in records)), "runs": records}
    args.inventory.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(result["counts"]))


if __name__ == "__main__":
    main()
