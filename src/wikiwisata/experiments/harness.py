"""Runner skeleton untuk B0 sampai B6."""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Any

import yaml

from wikiwisata.experiments.config import SPLIT_FILES, adapter_weights, load_config
from wikiwisata.experiments.manifest import (
    build_manifest,
    sha256_file,
    write_manifest,
)
from wikiwisata.experiments.model_registry import model_source, verify_registered_model
from wikiwisata.experiments.prompt_manager import get_entry, prompt_hashes, verify_hashes

REPO_ROOT = Path(__file__).resolve().parents[3]


def _index_hash(path: Path, config: dict[str, Any]) -> str | None:
    if not path.exists():
        return None
    if not config.get("retrieval", {}).get("enabled"):
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None

    if data.get("index_hash"):
        return str(data["index_hash"])

    hashes = data.get("index_hashes", {})
    chunking = config.get("retrieval", {}).get("chunking")
    if chunking and hashes.get(chunking):
        return str(hashes[chunking])
    if hashes.get("listing"):
        return str(hashes["listing"])
    return None


def _local_safetensor_hashes(location: Path) -> dict[str, str]:
    if not location.is_dir():
        raise ValueError(f"Direktori model lokal tidak ada: {location}")
    model_files = sorted(
        path for path in location.iterdir()
        if path.is_file()
        and path.suffix in {".safetensors", ".json", ".txt", ".model", ".jinja"}
    )
    if not any(path.suffix == ".safetensors" for path in model_files):
        raise ValueError(f"Tidak ada safetensors untuk fingerprint checkpoint: {location}")
    return {path.name: sha256_file(path) for path in model_files}


def _checkpointed_run(config, manifest, run_dir, *, resume):
    """Resume only an ordered prefix with matching run inputs."""
    import fcntl

    import torch

    from wikiwisata.experiments.pipeline import (
        _retriever_for_config,
        load_split,
        run_items,
        summarize,
    )

    checkpoint = run_dir / "outputs.checkpoint.jsonl"
    manifest_path = run_dir / "manifest.json"
    split, seed = manifest["split"], manifest["seed"]
    questions = load_split(split)
    with (run_dir / ".writer.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if resume:
            previous = json.loads(manifest_path.read_text())
            if "summary" in previous:
                raise ValueError("Run sudah selesai")
            for key in manifest.keys() - {"run_id", "created_at"}:
                if manifest[key] != previous.get(key):
                    raise ValueError(f"Input resume berbeda: {key}")
            manifest = previous
        rows = (
            [json.loads(line) for line in checkpoint.read_text().splitlines()]
            if checkpoint.exists() else []
        )
        if (len(rows) > len(questions)
            or any(row.get("id") != question["id"]
                   or row.get("seed") != seed or row.get("config_id") != config["id"]
                   for row, question in zip(rows, questions))):
            raise ValueError("Checkpoint bukan prefix dari split/seed/config yang sama")

        initial_count = len(rows)
        timer = time.perf_counter()
        cuda = torch.cuda.is_available()
        if cuda:
            torch.cuda.reset_peak_memory_stats()

        def save(item):
            rows.append(item)
            _write_jsonl(checkpoint, rows)
            print(f"{len(rows)}/{len(questions)} {item['id']}", flush=True)

        if initial_count < len(questions):
            run_items(config, questions[initial_count:], seed,
                      retriever=_retriever_for_config(config), split=split, on_item=save)
        result = {
            "items": rows, "summary": summarize(rows, config["id"], split, seed),
        }
        if len(rows) != len(questions):
            raise RuntimeError("Jumlah output tidak cocok dengan split")
        manifest["profile"] = {
            "current_segment_seconds": round(time.perf_counter() - timer, 2),
            "resumed_prefix_items": initial_count,
            "cuda_peak_allocated_mib": round(torch.cuda.max_memory_allocated() / 2**20, 2)
            if cuda else None,
            "cuda_peak_reserved_mib": round(torch.cuda.max_memory_reserved() / 2**20, 2)
            if cuda else None,
        }
        _finalize_run(result, run_dir, manifest)
        return result


def _write_jsonl(path, rows):
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    temporary.replace(path)


def _finalize_run(result, run_dir, manifest):
    _write_jsonl(run_dir / "outputs.jsonl", result["items"])
    (run_dir / "summary.json").write_text(
        json.dumps(result["summary"], indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    manifest["per_item"] = [
        {
            "id": item["id"],
            "slice": item["slice"],
            "prompt_tokens": item["prompt_tokens"],
            "output_tokens": item["output_tokens"],
            "latency_ms": item["latency_ms"],
            "parse_ok": item["parse_error"] is None,
            "verdict": (item["output"] or {}).get("verdict"),
        }
        for item in result["items"]
    ]
    manifest["summary"] = result["summary"]
    target = run_dir / "manifest.json"
    temporary = run_dir / "manifest.json.tmp"
    write_manifest(manifest, temporary)
    temporary.replace(target)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Jalankan satu konfigurasi Wikiwisata."
    )
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--split", default="dev")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--output-dir", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--checkpoint", action="store_true")
    mode.add_argument("--resume", type=Path)
    args = parser.parse_args(argv)
    checkpointed = args.checkpoint or args.resume is not None
    if (checkpointed and args.dry_run) or (args.resume and args.output_dir):
        parser.error("--resume memakai direktori run yang sudah ada dan tanpa --dry-run")

    config = load_config(args.config)
    seed = args.seed if args.seed is not None else int(config.get("seed", 13))

    prompts_dir = REPO_ROOT / "prompts"
    verify_hashes(prompts_dir)

    prompt_ids = [
        config["prompt"], *config.get("prompt_modules", []),
        config.get("format_repair_prompt", "format_repair"),
    ]
    verification = config.get("verification", {})
    if verification.get("enabled") and verification.get("claim_prompt"):
        prompt_ids.append(verification["claim_prompt"])
    if config.get("tools", {}).get("enabled"):
        prompt_ids.append("tool_plan")
    prompt_ids = list(dict.fromkeys(prompt_ids))
    hashes = prompt_hashes(prompts_dir, prompt_ids)

    index_manifest = REPO_ROOT / "data/indexes/index_manifest.json"
    split_file = SPLIT_FILES.get(args.split)
    if split_file is None:
        parser.error(f"Split tidak dikenal: {args.split}")
    split_path = REPO_ROOT / "data/benchmark" / split_file
    split_hash = None
    if split_path.exists():
        split_hash = sha256_file(split_path)
    elif not args.dry_run:
        parser.error(
            f"Dataset split tidak ada: {split_path}. "
            "Untuk uji cepat, pakai --split smoke."
        )
    else:
        print(
            f"Peringatan: {split_path} belum ada; split_hash null.",
        )
    try:
        weights = None if args.dry_run else adapter_weights(config, REPO_ROOT)
    except (FileNotFoundError, ValueError) as error:
        parser.error(str(error))

    try:
        config_label = str(Path(args.config).resolve().relative_to(REPO_ROOT))
    except ValueError:
        config_label = str(Path(args.config).resolve())

    manifest = build_manifest(
        config=config,
        config_path=config_label,
        prompt_hashes=hashes,
        index_hash=_index_hash(index_manifest, config),
        split=args.split,
        split_hash=split_hash,
        adapter_hash=sha256_file(weights) if weights else None,
        seed=seed,
        dry_run=args.dry_run,
        repo_root=REPO_ROOT,
    )

    runtime_files = [
        *sorted((REPO_ROOT / "src/wikiwisata").rglob("*.py")),
        *sorted((REPO_ROOT / "schemas").rglob("*.json")),
    ]
    prompt = get_entry(prompts_dir, config["prompt"])
    if prompt.get("few_shot"):
        runtime_files.append(prompts_dir / prompt["few_shot"])
    if config.get("model", {}).get("registry"):
        runtime_files.append(REPO_ROOT / config["model"]["registry"])
    if config.get("retrieval", {}).get("enabled"):
        strategy = config["retrieval"].get("chunking", "fixed")
        runtime_files.append(REPO_ROOT / "configs/pipeline.yaml")
        runtime_files.extend(
            index_manifest.parent / f"{strategy}_{suffix}"
            for suffix in ("index.json", "chunks.jsonl", "dense.npy")
        )
    if "tool_plan" in prompt_ids:
        runtime_files.extend(
            REPO_ROOT / path for path in (
                "data/indexes/listing_chunks.jsonl", "data/tool_fixtures/currency_rates.csv",
            )
        )
    manifest["runtime_file_sha256"] = {
        path.relative_to(REPO_ROOT).as_posix(): sha256_file(path)
        for path in runtime_files if path.is_file()
    }
    manifest["runtime_files_missing"] = [
        path.relative_to(REPO_ROOT).as_posix() for path in runtime_files if not path.is_file()
    ]

    if checkpointed:
        model = config["model"]
        location = Path(model_source(config))
        if model.get("backend", "transformers") != "transformers" or not location.is_dir():
            parser.error("Checkpoint fase ini memerlukan model Transformers lokal")
        retrieval = config.get("retrieval", {})
        try:
            manifest["checkpoint_model_sha256"] = _local_safetensor_hashes(location)
            if retrieval.get("enabled") and retrieval.get("backend") == "hybrid_rerank":
                reranker = retrieval.get("reranker_model")
                if not reranker:
                    raise ValueError("Checkpoint rerank memerlukan retrieval.reranker_model lokal")
                manifest["checkpoint_reranker_sha256"] = _local_safetensor_hashes(Path(reranker))
        except ValueError as error:
            parser.error(str(error))
        if weights is not None:
            manifest["checkpoint_adapter_config_sha256"] = sha256_file(
                weights.with_name("adapter_config.json")
            )

    registered = verify_registered_model(config)
    if registered is not None:
        manifest["registered_model_sha256"] = registered
        manifest["protocol"] = config.get("protocol", {})

    if args.resume:
        run_dir = args.resume
    else:
        output_dir = args.output_dir or (REPO_ROOT / "artifacts/ian/runs")
        run_dir = output_dir / manifest["run_id"]
        run_dir.mkdir(parents=True, exist_ok=False)
        write_manifest(manifest, run_dir / "manifest.json")
        (run_dir / "config.resolved.yaml").write_text(
            yaml.safe_dump(config, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )

    print(run_dir / "manifest.json", flush=True)
    if args.dry_run:
        return 0
    if checkpointed:
        result = _checkpointed_run(config, manifest, run_dir, resume=args.resume is not None)
    else:
        from wikiwisata.experiments.pipeline import run

        result = run(config, split=args.split, seed=seed)
        _finalize_run(result, run_dir, manifest)

    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
