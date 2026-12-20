"""Run new canonical dev configurations once and resume complete item prefixes."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from pathlib import Path

import yaml

from wikiwisata.evaluation.answer_metrics import evaluate
from wikiwisata.experiments.config import load_config
from wikiwisata.experiments.manifest import sha256_file

ROOT = Path(__file__).resolve().parents[1]
CONFIGS = {
    "B0": "configs/experiments/b0_baseline.yaml",
    "B1": "configs/experiments/b1_structured_abstain.yaml",
    "B2": "configs/experiments/b2_retrieval_variant.yaml",
    "B3": "configs/experiments/b3_metadata_filtered.yaml",
    "B4": "configs/experiments/b4_planner_verifier.yaml",
    "B5": "configs/experiments/b5_lora_qlora.yaml",
    "A3": "configs/canonical/a3_no_verifier.yaml",
    "A6": "configs/canonical/a6_fixed.yaml",
    "A7": "configs/canonical/a7_2k.yaml",
    "B6": "configs/canonical/b6_b4_dev.yaml",
    "A5": "configs/canonical/b6_b4_no_tools_dev.yaml",
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--arms", nargs="+", choices=CONFIGS, default=list(CONFIGS))
    args = parser.parse_args()
    args.root = args.root.resolve()
    args.root.mkdir(parents=True, exist_ok=True)
    snapshots = args.root / "configs"
    snapshots.mkdir(exist_ok=True)
    for arm in args.arms:
        config = load_config(ROOT / CONFIGS[arm])
        snapshot = snapshots / f"{arm}.yaml"
        text = yaml.safe_dump(config, allow_unicode=True, sort_keys=False)
        if snapshot.exists() and snapshot.read_text() != text:
            raise ValueError(f"Configuration changed for existing arm: {arm}")
        snapshot.write_text(text)
        candidates = sorted((args.root / "runs").glob(f"{config['id']}-dev-13-*"))
        if len(candidates) > 1:
            raise ValueError(f"Ambiguous arm, select existing run manually: {arm}")
        run = candidates[0] if candidates else None
        if run and (run / "answer_metrics.json").is_file():
            print("Already complete", arm, run, flush=True)
            continue
        if run and "summary" not in json.loads((run / "manifest.json").read_text()):
            mode = ["--resume", str(run)]
        elif run:
            mode = None
        else:
            mode = ["--checkpoint", "--output-dir", str(args.root / "runs")]
        start = time.perf_counter()
        if mode is not None:
            command = [
                str(ROOT / ".venv/bin/python"), "-m", "wikiwisata.experiments.harness",
                "--config", str(snapshot), "--split", "dev", "--seed", "13", *mode,
            ]
            print("Start", arm, flush=True)
            with (args.root / f"{arm}.log").open("a") as log:
                process = subprocess.run(command, check=False, cwd=ROOT, env=os.environ,
                                         stdout=log, stderr=subprocess.STDOUT)
            if process.returncode:
                raise SystemExit(f"{arm} failed {process.returncode}, checkpoint preserved")
        if run is None:
            (run,) = (args.root / "runs").glob(f"{config['id']}-dev-13-*")
        rows = [json.loads(line) for line in (run / "outputs.jsonl").read_text().splitlines()]
        questions = ROOT / "data/benchmark/questions_dev.jsonl"
        qrels = ROOT / "data/benchmark/qrels_dev.jsonl"
        metric = evaluate(run, qrels, questions)
        assert len(rows) == metric["items"] == 25
        metric["provenance"] = {
            str(path.relative_to(ROOT)): sha256_file(path)
            for path in (run / "outputs.jsonl", run / "manifest.json", questions, qrels)
        }
        (run / "answer_metrics.json").write_text(
            json.dumps(metric, indent=2, ensure_ascii=False) + "\n",
        )
        print("Finish", arm, run, round(time.perf_counter() - start, 2), flush=True)


if __name__ == "__main__":
    main()
