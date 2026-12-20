"""Revalidate only the verifier on canonical seed-13 dev inputs saved before the fix."""

from __future__ import annotations

import argparse
import json
import time
from collections import Counter
from dataclasses import asdict
from pathlib import Path

import torch
import yaml

from wikiwisata.evaluation.answer_metrics import evaluate, load_jsonl
from wikiwisata.evaluation.decision_provenance import decision_provenance
from wikiwisata.experiments.adaptive import SCHEMA_PATH, enforce_claim_support
from wikiwisata.experiments.config import adapter_weights, load_config
from wikiwisata.experiments.generate import load_model
from wikiwisata.experiments.harness import _write_jsonl
from wikiwisata.experiments.manifest import sha256_file
from wikiwisata.experiments.model_registry import verify_registered_model
from wikiwisata.experiments.parse import parse_answer_with_normalization
from wikiwisata.experiments.pipeline import load_split, summarize
from wikiwisata.experiments.prompt_manager import prompt_hashes, read_prompt, verify_hashes
from wikiwisata.experiments.retrieval import (
    ensure_citations,
    format_passages,
    normalize_citations,
    normalize_evidence,
)
from wikiwisata.experiments.stages.verifier import apply_verification, verify_claims_in_context

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = ROOT / "data/benchmark/questions_dev.jsonl"
QRELS = ROOT / "data/benchmark/qrels_dev.jsonl"
CHUNKS = ROOT / "data/indexes/fixed_chunks.jsonl"
PROMPTS = ROOT / "prompts"
OLD = ROOT / "artifacts/ian/eval/canonical_migration_20261213/canonical_dev_gpu"
CONFIGS = {
    "B4": "experiments/b4_planner_verifier",
    "B5": "experiments/b5_lora_qlora",
    "A6": "canonical/a6_fixed",
    "A7": "canonical/a7_2k",
    "B6": "canonical/b6_b4_dev",
    "A5": "canonical/b6_b4_no_tools_dev",
}


def save_json(path, payload):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    tmp.replace(path)


def replay_item(row, config, chunks, tokenizer):
    attempt, = row["answer_attempts"]
    assert attempt["selected"] and not row["format_repair"]
    passages = [chunks[pid] for pid in row["retrieved_passage_ids"]]
    context = format_passages(passages)
    parsed, normalized = parse_answer_with_normalization(row["raw_output"], SCHEMA_PATH)
    assert normalized == row["normalized"]
    parsed, dropped = normalize_citations(parsed, passages)
    parsed, _ = normalize_evidence(parsed, passages)
    parsed["meta"].update(config_id=row["config_id"], prompt_id=row["prompt_id"],
                          prompt_version=row["prompt_version"])
    parsed["tool_calls"] = row["tool_calls"]
    # Cross-check the reconstruction against the tokenizer count recorded by v1.1.
    original_prompt = (
        read_prompt(PROMPTS, "claim_verifier")
        + f"\n\nPertanyaan: {row['question']}"
        + f"\n\nKlaim:\n{json.dumps(parsed['claims'], ensure_ascii=False)}"
        + f"\n\nPassage:\n{context}"
    )
    chat = tokenizer.apply_chat_template(
        [{"role": "user", "content": original_prompt}], tokenize=False, add_generation_prompt=True,
    )
    old_tokens = len(tokenizer(chat)["input_ids"])
    original = attempt["verifier"]
    assert old_tokens == original["prompt_tokens"], (row["id"], old_tokens, original["prompt_tokens"])

    started = time.perf_counter()
    report, generations = verify_claims_in_context(
        row["question"], parsed["claims"], passages, config, 13,
    )
    apply_verification(parsed, report)
    ensure_citations(parsed, passages)
    cause = enforce_claim_support(parsed, report)
    updated = {
        **row, "output": parsed, "claim_verification": report, "citations_dropped": dropped,
        "abstain_cause": cause, "verifier_raw": generations[0].text if generations else None,
        "claims_downgraded": sum(x["status"] == "supported" and y["status"] != "supported"
                                 for x, y in zip(report["before"], parsed["claims"], strict=True)),
        "answer_attempts": [{**attempt, "verifier": asdict(generations[0]) if generations else None,
                             "verifier_repair": asdict(generations[1]) if len(generations) > 1 else None,
                             "claim_verification": report, "parsed": parsed}],
        "replay": {"historical_verifier_prompt_tokens_reproduced": old_tokens,
                   "verifier_wall_seconds": time.perf_counter() - started},
    }
    fields = {"prompt_tokens": "prompt_tokens", "output_tokens": "output_tokens",
              "latency_ms": "latency_ms"}
    for key, field in fields.items():
        delta = sum(getattr(gen, field) for gen in generations) - original[field]
        updated[key] = round(row[key] + delta, 1)
        if key.endswith("tokens"):
            updated[key] = int(updated[key])
    historical_totals = row["generation_totals_all_attempts"]
    updated["generation_totals_all_attempts"] = {
        **historical_totals, "prompt_tokens": updated["prompt_tokens"],
        "output_tokens": updated["output_tokens"], "generation_latency_ms": updated["latency_ms"],
        "scope": "historical upstream plus fresh verifier; excludes retrieval and wall overhead",
    }
    updated["decision_provenance"] = decision_provenance(updated)
    return updated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", choices=CONFIGS, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    config_path = ROOT / f"configs/{CONFIGS[args.arm]}.yaml"
    config = load_config(config_path)
    historical_config = yaml.safe_load((OLD / f"configs/{args.arm}.yaml").read_text())
    comparable = {
        **config, "verification": config["verification"].copy(), "tools": config["tools"].copy(),
        "prompt_modules": historical_config["prompt_modules"],
    }
    for key in ("claim_prompt", "claim_max_repair", "short_evidence_ids"):
        comparable["verification"].pop(key, None)
    # The tool trace is frozen upstream. Exercise the new dispatch policy in live B6 separately.
    comparable["tools"].pop("search_category_policy", None)
    assert comparable == historical_config and not config["verification"]["answer_retry"]
    run, = (OLD / "runs").glob(f"{config['id']}-dev-13-*")
    saved_manifest = json.loads((run / "manifest.json").read_text())
    assert saved_manifest["split"] == "dev" and saved_manifest["seed"] == 13
    assert saved_manifest["split_hash"] == sha256_file(QUESTIONS)
    chunks_key = CHUNKS.relative_to(ROOT).as_posix()
    assert saved_manifest["runtime_file_sha256"][chunks_key] == sha256_file(CHUNKS)
    weights = adapter_weights(config, ROOT)
    assert saved_manifest["adapter_hash"] == (sha256_file(weights) if weights else None)
    assert saved_manifest["registered_model_sha256"] == verify_registered_model(config)
    if weights:
        assert saved_manifest["checkpoint_adapter_config_sha256"] == sha256_file(
            weights.with_name("adapter_config.json"),
        )
    inputs = [QUESTIONS, QRELS, CHUNKS, run/"outputs.jsonl", run/"manifest.json",
              run/"config.resolved.yaml", config_path]
    baseline_rows = load_jsonl(run / "outputs.jsonl")
    assert [row["id"] for row in baseline_rows] == [question["id"] for question in load_split("dev")]
    assert all(row["seed"] == 13 and row["config_id"] == config["id"] for row in baseline_rows)
    assert len(baseline_rows) == 25
    chunks = {}
    for chunk in load_jsonl(CHUNKS):
        pid = str(chunk.get("chunk_id") or chunk["passage_id"])
        assert pid not in chunks
        chunks[pid] = {**chunk, "passage_id": pid,
                       "lastedit": chunk.get("lastedit") or (chunk.get("listing") or {}).get("lastedit")}

    verify_hashes(PROMPTS)
    hashes = prompt_hashes(PROMPTS, ["claim_verifier", *config["prompt_modules"]])
    assert hashes["claim_verifier"] == saved_manifest["prompt_hashes"]["claim_verifier"]
    runtime = [Path(__file__).resolve(), SCHEMA_PATH, *sorted((ROOT/"src/wikiwisata").rglob("*.py"))]
    fingerprint = {
        "scope": "dev only, new verifier with frozen retrieval/tool/answer; no factual grading",
        "arm": args.arm, "seed": 13, "split": "dev", "source_run": saved_manifest["run_id"],
        "effective_config": config, "model_sha256": saved_manifest["registered_model_sha256"],
        "adapter_sha256": saved_manifest["adapter_hash"], "index_hash": saved_manifest["index_hash"],
        "prompt_hashes": hashes, "ids": [row["id"] for row in baseline_rows],
        "sha256": {str(p.relative_to(ROOT)): sha256_file(p) for p in [*inputs, *runtime]},
    }
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    manifest_file = output / "replay_manifest.json"
    checkpoint_file = output / "outputs.checkpoint.jsonl"
    if manifest_file.exists():
        assert json.loads(manifest_file.read_text()) == fingerprint, "Replay inputs changed"
        if (output / "metrics.json").exists():
            print(f"{args.arm} already completed", flush=True)
            return
    else:
        assert not checkpoint_file.exists()
        save_json(manifest_file, fingerprint)
    rows = load_jsonl(checkpoint_file) if checkpoint_file.exists() else []
    assert [row["id"] for row in rows] == fingerprint["ids"][:len(rows)]
    initial = len(rows)
    started = time.perf_counter()
    torch.cuda.reset_peak_memory_stats()
    tokenizer, model = load_model(config)
    for row in baseline_rows[initial:]:
        new = replay_item(row, config, chunks, tokenizer) if row["answer_attempts"] else row
        rows.append(new)
        _write_jsonl(checkpoint_file, rows)
        result = new.get("claim_verification") or {}
        print(args.arm, len(rows), new["id"], result.get("status"), result.get("reason"), flush=True)

    _write_jsonl(output / "outputs.jsonl", rows)
    records = [row["claim_verification"] for row in rows if row.get("claim_verification")]
    profile = {
        "cuda_peak_allocated_mib": round(torch.cuda.max_memory_allocated() / 2**20, 2),
        "cuda_peak_reserved_mib": round(torch.cuda.max_memory_reserved() / 2**20, 2),
        "segment_seconds": time.perf_counter() - started, "resume_prefix": initial,
        "scope": "verifier plus model load only, no reranker execution",
        "actual_adapter_active": getattr(model, "active_adapters", []) if weights else [],
        "actual_nf4": model.is_loaded_in_4bit,
    }
    save_json(output / "metrics.json", {
        "profile": profile, "summary": summarize(rows, config["id"], "dev", 13),
        "automatic_qrels_metrics": evaluate(output, QRELS, QUESTIONS),
        "verifier_items": Counter(r["status"] for r in records),
        "verifier_first_attempt": Counter(
            r["attempts"][0].get("encoding", r["attempts"][0]["status"])
            for r in records if r["attempts"]
        ),
        "verifier_outcomes": Counter(c["status"] for r in records for c in r["results"]),
        "output_sha256": sha256_file(output / "outputs.jsonl"),
    })


if __name__ == "__main__":
    main()
