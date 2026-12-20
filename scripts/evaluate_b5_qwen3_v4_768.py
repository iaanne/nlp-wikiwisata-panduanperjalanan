"""Run matched B4/B5 Qwen3-4B evaluation and compute per-run answer metrics."""

from __future__ import annotations

import contextlib
import gc
import io
import json
import time
from pathlib import Path

import torch

from wikiwisata.evaluation.answer_metrics import evaluate
from wikiwisata.experiments.harness import main as run_harness
from wikiwisata.experiments.generate import _MODEL_CACHE

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "artifacts/ian/runs"
LOGS = ROOT / "artifacts/ian/eval/qwen3_4b_768_eval_logs"
JOBS = [
    ("configs/experiments/b4_qwen3_4b_qlora_v4.yaml", "dev", 13),
    *[("configs/experiments/b4_qwen3_4b_qlora_v4.yaml", "test", seed) for seed in (13, 14, 15)],
    ("configs/experiments/b5_qwen3_4b_qlora_v4_768.yaml", "dev", 13),
    *[("configs/experiments/b5_qwen3_4b_qlora_v4_768.yaml", "test", seed) for seed in (13, 14, 15)],
]


def now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def run_one(config: str, split: str, seed: int) -> None:
    config_path = ROOT / config
    config_id = "B4Q3V4" if "/b4_" in config else "B5Q3V4-768"
    matches = []
    for path in RUNS.glob(f"{config_id}-{split}-{seed}-*"):
        try:
            metrics = json.loads((path / "answer_metrics.json").read_text(encoding="utf-8"))
            summary = json.loads((path / "summary.json").read_text(encoding="utf-8"))
            if metrics.get("items") == summary.get("items"):
                matches.append(path)
        except (OSError, json.JSONDecodeError):
            continue
    if matches:
        print(f"[{now()}] skip valid run {matches[-1]}", flush=True)
        return

    print(f"[{now()}] start {config_id} {split} seed={seed}", flush=True)
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        code = run_harness(["--config", str(config_path), "--split", split, "--seed", str(seed)])
    output = captured.getvalue()
    LOGS.mkdir(parents=True, exist_ok=True)
    (LOGS / f"{config_id}-{split}-{seed}.log").write_text(output, encoding="utf-8")
    if code:
        raise RuntimeError(f"harness returned {code}; see {LOGS / f'{config_id}-{split}-{seed}.log'}")

    manifest_line = next((line.strip() for line in output.splitlines() if line.strip().endswith("manifest.json")), None)
    if not manifest_line:
        raise RuntimeError(f"harness did not report manifest path; see {LOGS / f'{config_id}-{split}-{seed}.log'}")
    run_dir = Path(manifest_line).parent
    if split == "dev":
        questions = ROOT / "data/benchmark/questions_dev.jsonl"
        qrels = ROOT / "data/benchmark/qrels_dev.jsonl"
    else:
        questions = ROOT / "data/benchmark/test.jsonl"
        qrels = ROOT / "data/benchmark/qrels_test.adjudicated.jsonl"
    result = evaluate(run_dir, qrels, questions)
    metrics_path = run_dir / "answer_metrics.json"
    metrics_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
    outputs = [line for line in (run_dir / "outputs.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(outputs) != summary["items"] or result["items"] != summary["items"]:
        raise RuntimeError(f"item count mismatch in {run_dir}")
    print(json.dumps({"at": now(), "run": run_dir.name, "items": result["items"], "overall": result["overall"]}, ensure_ascii=False), flush=True)
def main() -> None:
    active_config = None
    for config, split, seed in JOBS:
        if active_config is not None and config != active_config:
            _MODEL_CACHE.clear()
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        active_config = config
        run_one(config, split, seed)
    _MODEL_CACHE.clear()
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    print(f"[{now()}] all B4/B5 Qwen3 evaluations complete", flush=True)


if __name__ == "__main__":
    main()
