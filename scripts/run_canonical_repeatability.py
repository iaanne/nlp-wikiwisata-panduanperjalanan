"""Prepare canonical repeatability and run it only from frozen components and a separate protocol approval."""

from __future__ import annotations

import argparse
import csv
import fcntl
import json
import os
import subprocess
import sys
from pathlib import Path

from scripts.run_canonical_dev import ROOT
from scripts.seed_variance import summarize
from wikiwisata.evaluation.answer_metrics import evaluate, load_jsonl
from wikiwisata.experiments.config import adapter_weights
from wikiwisata.experiments.harness import _index_hash
from wikiwisata.experiments.manifest import (
    canonical_json,
    package_versions,
    sha256_file,
    sha256_text,
)
from wikiwisata.experiments.prompt_manager import get_entry, prompt_hashes

BENCHMARK = ROOT / "data/benchmark"
SEEDS = (13, 14, 15)
FREEZE = ROOT / "configs/canonical/freeze-v2.json"


def write_json(path: Path, value: dict) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    temporary.replace(path)


def build_plan(arms: list[str] | None = None) -> dict:
    digest = sha256_file(FREEZE)
    if digest != json.loads(FREEZE.with_suffix(".seal.json").read_text())["sha256"]:
        raise ValueError("SHA-256 freeze canonical berubah.")
    frozen = json.loads(FREEZE.read_text())
    core = frozen["core"]
    verifier = frozen["verifier"]
    if core["status"] != "FROZEN":
        raise ValueError("Core canonical belum dibekukan.")
    selected = arms if arms is not None else list(core["arms"])
    if not selected or len(set(selected)) != len(selected) or set(selected) - core["arms"].keys():
        raise ValueError("Arm duplikat atau di luar freeze ini. B6/A5 belum tersedia.")
    if core["package_versions"] != package_versions():
        raise ValueError("Versi paket runtime berbeda dari freeze canonical.")

    groups = core["resources"]
    configs = {}
    dependencies = set()
    for name in selected:
        arm = core["arms"][name]
        config = arm["config"]
        dependencies.update(arm["resources"])
        if name in verifier["arms"]:
            if verifier["status"] != "FROZEN":
                raise ValueError(f"{name} memerlukan verifier beku.")
            config["verification"].update(verifier["settings"])
            config["prompt_modules"].append(verifier["settings"]["claim_prompt"])
            dependencies.add("verifier")
        if sha256_text(canonical_json(config)) != arm["effective_config_sha256"]:
            raise ValueError(f"Hash konfigurasi efektif berbeda: {name}")
        configs[name] = config

    runtime = {}
    for group in sorted(dependencies):
        asset = verifier["resources"] if group == "verifier" else groups[group]
        if "prompt_entry" in asset:
            entry = asset["prompt_entry"]
            if get_entry(ROOT / "prompts", entry["id"]) != entry:
                raise ValueError(f"Entri registry prompt beku berubah: {entry['id']}")
        base = ROOT / asset["root"]
        for name, expected in asset["sha256"].items():
            if sha256_file(base / name) != expected:
                raise ValueError(f"Resource beku berubah atau hilang: {group}/{name}")
            if asset["root"] == ".":
                runtime[name] = expected

    split = json.loads((BENCHMARK / "split.json").read_text())
    return {
        "status": "frozen_components_protocol_pending",
        "freeze_sha256": digest,
        "protocol": "A_public_benchmark_retrospective",
        "scope": "non-blind, fixed-chunk primary, qrels only in evaluator",
        "split": "test",
        "seeds": list(SEEDS),
        "ordered_ids": split["test_ids"],
        "questions_lf_sha256": split["test_question_sha256"],
        "qrels_lf_sha256": split["qrels_test_sha256"],
        "effective_configs": configs,
        "model_sha256": groups["generator"]["sha256"],
        "reranker_sha256": groups["reranker"]["sha256"] if "reranker" in dependencies else None,
        "embedder_sha256": groups["embedder"]["sha256"] if "embedder" in dependencies else None,
        "package_versions": core["package_versions"],
        "runtime_sha256": runtime,
        "runner_sha256": sha256_file(Path(__file__)),
    }


def check_approval(plan_path: Path, approval_path: Path, plan: dict) -> dict:
    approval = json.loads(approval_path.read_text())
    if (
        approval.get("plan_sha256") != sha256_file(plan_path)
        or approval.get("protocol") != plan["protocol"]
        or approval.get("test_execution") != "approved"
        or approval.get("blind") is not False
        or not approval.get("decision_reference")
    ):
        raise ValueError("Diperlukan persetujuan eksplisit protokol test A untuk SHA-256 plan ini.")
    return approval


def run_series(root: Path, plan: dict, approval: dict) -> None:
    questions = BENCHMARK / "test.jsonl"
    qrels = BENCHMARK / "qrels_test.adjudicated.jsonl"
    for path, key in ((questions, "questions_lf_sha256"), (qrels, "qrels_lf_sha256")):
        digest = sha256_text(path.read_text(encoding="utf-8"))
        if digest != plan[key]:
            raise ValueError(f"Hash segel berbeda: {path.name}")

    metrics_by_cell = {}
    env = {**os.environ, "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
    for arm, config in plan["effective_configs"].items():
        snapshot = root / f"{arm}.config.json"
        if not snapshot.exists():
            write_json(snapshot, config)
        if json.loads(snapshot.read_text()) != config:
            raise ValueError(f"Konfigurasi snapshot berubah: {arm}")
        expected_config_hash = sha256_text(canonical_json(config))
        expected_index_hash = _index_hash(ROOT / "data/indexes/index_manifest.json", config)
        weights = adapter_weights(config, ROOT)
        expected_adapter_hash = sha256_file(weights) if weights else None
        expected_prompts = prompt_hashes(ROOT / "prompts", [
            config["prompt"], *config["prompt_modules"],
            config.get("format_repair_prompt", "format_repair"),
        ])
        expected_reranker = (
            plan["reranker_sha256"] if config.get("retrieval", {}).get("backend") == "hybrid_rerank"
            else None
        )
        for seed in SEEDS:
            cell = root / arm / str(seed)
            cell.mkdir(parents=True, exist_ok=True)
            runs = sorted(cell.glob(f"{config['id']}-test-{seed}-*"))
            if len(runs) > 1:
                raise ValueError(f"Run ambigu: {cell}")
            manifest = json.loads((runs[0] / "manifest.json").read_text()) if runs else {}
            if "summary" not in manifest:
                mode = ["--resume", str(runs[0])] if runs else [
                    "--checkpoint", "--output-dir", str(cell),
                ]
                command = [
                    sys.executable, "-m", "wikiwisata.experiments.harness",
                    "--config", str(snapshot), "--split", "test", "--seed", str(seed), *mode,
                ]
                with (cell / "run.log").open("a") as log:
                    subprocess.run(command, cwd=ROOT, env=env, check=True,
                                   stdout=log, stderr=subprocess.STDOUT)
                (run,) = cell.glob(f"{config['id']}-test-{seed}-*")
                manifest = json.loads((run / "manifest.json").read_text())
            else:
                run = runs[0]

            rows = load_jsonl(run / "outputs.jsonl")
            if (
                manifest["split"] != "test" or manifest["seed"] != seed
                or manifest["config_hash"] != expected_config_hash
                or manifest["split_hash"] != sha256_file(questions)
                or manifest["index_hash"] != expected_index_hash
                or manifest["package_versions"] != plan["package_versions"]
                or manifest["adapter_hash"] != expected_adapter_hash
                or manifest["prompt_hashes"] != expected_prompts
                or manifest["checkpoint_model_sha256"] != plan["model_sha256"]
                or manifest.get("checkpoint_reranker_sha256") != expected_reranker
                or any(plan["runtime_sha256"][path] != digest
                       for path, digest in manifest["runtime_file_sha256"].items()
                       if path in plan["runtime_sha256"])
                or [row["id"] for row in rows] != plan["ordered_ids"]
                or any(row["seed"] != seed or row["config_id"] != config["id"] for row in rows)
            ):
                raise ValueError(f"Provenance run tidak cocok: {run}")
            metric_path = run / "answer_metrics.public.json"
            provenance = {
                "protocol": plan["protocol"], "decision_reference": approval["decision_reference"],
                "blind": False, "manifest_sha256": sha256_file(run / "manifest.json"),
                "output_sha256": sha256_file(run / "outputs.jsonl"),
                "qrels_lf_sha256": plan["qrels_lf_sha256"],
            }
            if metric_path.exists():
                metrics = json.loads(metric_path.read_text())
                if metrics["protocol_provenance"] != provenance:
                    raise ValueError(f"Provenance metrik berubah: {metric_path}")
            else:
                metrics = evaluate(run, qrels, questions)
                if metrics["items"] != len(rows):
                    raise ValueError(f"Jumlah metrik tidak cocok: {run}")
                metrics["protocol_provenance"] = provenance
                write_json(metric_path, metrics)
            metrics_by_cell[(arm, seed)] = metrics

    rows = summarize(metrics_by_cell)
    with (root / "seed_variance.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare", action="store_true")
    mode.add_argument("--approval", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--arms", nargs="+", help="Arm terpilih saat --prepare; default seluruh arm beku.")
    args = parser.parse_args()
    if args.prepare:
        if args.plan.exists():
            parser.error("Gunakan nama plan baru agar snapshot lama tetap utuh.")
        write_json(args.plan, build_plan(args.arms))
        return
    if args.arms:
        parser.error("--arms dipilih saat --prepare; scope eksekusi diambil dari plan.")
    if args.output is None:
        parser.error("--output wajib untuk eksekusi")
    plan = json.loads(args.plan.read_text())
    approval = check_approval(args.plan, args.approval, plan)
    if build_plan(list(plan["effective_configs"])) != plan:
        raise ValueError("Input runtime/config berubah setelah snapshot. Perlu validasi dan approval baru.")
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=True)
    with (root / ".series.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        provenance = root / "series_provenance.json"
        expected = {"plan_sha256": sha256_file(args.plan), "approval": approval}
        if provenance.exists() and json.loads(provenance.read_text()) != expected:
            raise ValueError("Direktori seri terikat pada plan atau approval lain.")
        if not provenance.exists():
            write_json(provenance, expected)
        run_series(root, plan, approval)


if __name__ == "__main__":
    main()
