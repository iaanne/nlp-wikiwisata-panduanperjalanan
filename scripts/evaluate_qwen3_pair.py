"""Run the matched Qwen3-4B NF4 control and adapter on dev or the recorded pilot."""

from __future__ import annotations

import argparse
import gc
import json
from pathlib import Path
from time import monotonic

import torch

from wikiwisata.evaluation.answer_metrics import evaluate, load_jsonl
from wikiwisata.experiments import adaptive, harness
from wikiwisata.experiments.config import load_config
from wikiwisata.experiments.generate import _MODEL_CACHE

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "artifacts/ian/runs"
BENCH = ROOT / "data/benchmark"
PILOT = ROOT / "artifacts/ian/eval/qwen3_4b_gpu_smoke_test_subset.jsonl"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "paired_pilot"), required=True)
    parser.add_argument("--seed", type=int, default=13)
    args = parser.parse_args()
    if not torch.cuda.is_available():
        parser.error("CUDA diperlukan untuk evaluasi ini.")
    is_pilot = args.split == "paired_pilot"
    questions = PILOT if is_pilot else BENCH / "questions_dev.jsonl"
    qrels = BENCH / ("qrels_test.adjudicated.jsonl" if is_pilot else "qrels_dev.jsonl")
    expected_ids = [row["id"] for row in load_jsonl(questions)]
    suffix = "pilot" if is_pilot else "dev"
    original_run_item = adaptive.run_item

    def trace_item(item, *item_args, **kwargs):
        started = monotonic()
        print(f"Start {item['id']}", flush=True)
        result = original_run_item(item, *item_args, **kwargs)
        print(f"Finish {item['id']} in {monotonic()-started:.1f} s", flush=True)
        return result

    adaptive.run_item = trace_item
    if is_pilot:
        harness.SPLIT_FILES[args.split] = str(questions)

    try:
        for arm in ("b4", "b5"):
            path = ROOT / f"configs/experiments/{arm}_qwen3_4b_paired_{suffix}.yaml"
            config_id = load_config(path)["id"]
            pattern = f"{config_id}-{args.split}-{args.seed}-*"
            existing = set(RUNS.glob(pattern))
            torch.cuda.reset_peak_memory_stats()
            started = monotonic()
            code = harness.main(
                ["--config", str(path), "--split", args.split, "--seed", str(args.seed)]
            )
            if code:
                raise SystemExit(code)
            (run,) = set(RUNS.glob(pattern)) - existing
            if [row["id"] for row in load_jsonl(run / "outputs.jsonl")] != expected_ids:
                raise ValueError(f"Urutan atau anggota split berbeda: {run}")
            (run / "answer_metrics.json").write_text(
                json.dumps(evaluate(run, qrels, questions), ensure_ascii=False, indent=2) + "\n"
            )
            profile = {
                "wall_seconds": round(monotonic() - started, 2),
                "cuda_peak_allocated_mib": round(torch.cuda.max_memory_allocated() / 2**20, 2),
                "cuda_peak_reserved_mib": round(torch.cuda.max_memory_reserved() / 2**20, 2),
            }
            (run / "profile.json").write_text(json.dumps(profile, indent=2) + "\n")
            print(f"Verified {run.name}: {profile}", flush=True)
            _MODEL_CACHE.clear()
            gc.collect()
            torch.cuda.empty_cache()
    finally:
        adaptive.run_item = original_run_item
        if is_pilot:
            harness.SPLIT_FILES.pop(args.split, None)


if __name__ == "__main__":
    main()
