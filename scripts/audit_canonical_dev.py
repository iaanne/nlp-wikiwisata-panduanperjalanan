"""Audit completed canonical dev runs offline; never generate or overwrite run files."""

from __future__ import annotations

import argparse
import copy
import json
from collections import Counter
from functools import cache
from pathlib import Path
from unittest.mock import patch

import yaml

from scripts.run_canonical_dev import CONFIGS
from wikiwisata.evaluation.answer_metrics import evaluate, load_jsonl
from wikiwisata.experiments.config import load_config
from wikiwisata.experiments.generate import Generation
from wikiwisata.experiments.harness import _index_hash
from wikiwisata.experiments.manifest import canonical_json, sha256_file, sha256_text
from wikiwisata.experiments.parse import extract_json, raw_schema_valid
from wikiwisata.experiments.pipeline import SCHEMA_PATH, summarize
from wikiwisata.experiments.prompt_manager import prompt_hashes
from wikiwisata.experiments.stages.verifier import verify_claims

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "artifacts/ian/eval/canonical_migration_20261213"


@cache
def digest(path: Path) -> str:
    return sha256_file(path)


def read(path: Path):
    return json.loads(path.read_text())


def differences(a, b, prefix=""):
    if isinstance(a, dict) and isinstance(b, dict):
        return [item for key in sorted(a.keys() | b.keys())
                for item in differences(a.get(key), b.get(key), f"{prefix}.{key}".strip("."))]
    return [] if a == b else [{"field": prefix, "left": a, "right": b}]


def stage_audit(rows):
    counts = Counter()
    problems = []
    for row in rows:
        for stage in ("planner", "evidence", "verifier"):
            raw = row.get(f"{stage}_raw")
            if not raw:
                continue
            counts[f"{stage}_raw_present"] += 1
            try:
                json.loads(raw)
                counts[f"{stage}_whole_json"] += 1
            except ValueError:
                pass
            try:
                parsed = extract_json(raw)
                counts[f"{stage}_extractable_object"] += isinstance(parsed, dict)
            except ValueError as error:
                problems.append({"id": row["id"], "stage": stage,
                                 "kind": "unparseable", "error": str(error)})
        for attempt in row.get("answer_attempts", []):
            for stage in ("answer", "repair", "verifier"):
                generation = attempt.get(stage)
                if generation is None:
                    continue
                counts[f"{stage}_calls"] += 1
                termination = generation.get("termination") or {}
                counts[f"{stage}_EOS"] += bool(termination.get("ended_with_eos"))
                counts[f"{stage}_cap_hit"] += bool(termination.get("at_token_cap"))
                if termination.get("at_token_cap"):
                    problems.append({"id": row["id"], "stage": stage, "kind": "cap_hit",
                                     "ended_with_eos": termination.get("ended_with_eos")})
    return {"counts": dict(counts), "problems": problems,
            "scope": "last saved planner/evidence raw; all saved answer attempts/verifiers; "
                     "planner/evidence/tool termination and earlier evidence raw are not saved"}


def audit(root: Path):
    questions_path = ROOT / "data/benchmark/questions_dev.jsonl"
    qrels_path = ROOT / "data/benchmark/qrels_dev.jsonl"
    questions = load_jsonl(questions_path)
    registry = read(ROOT / "configs/model_registry.json")
    sources = {str(questions_path.relative_to(ROOT)): digest(questions_path),
               str(qrels_path.relative_to(ROOT)): digest(qrels_path)}
    configs, manifests, outputs, records = {}, {}, {}, []
    for arm in CONFIGS:
        directory = root / ("canonical_dev" if arm in {"B0", "B1", "B2"}
                            else "canonical_dev_gpu")
        snapshot = directory / "configs" / f"{arm}.yaml"
        config = yaml.safe_load(snapshot.read_text())
        assert config == load_config(ROOT / CONFIGS[arm]), arm
        (run,) = (directory / "runs").glob(f"{config['id']}-dev-13-*")
        manifest, summary, metric = (read(run / name) for name in
                                     ("manifest.json", "summary.json", "answer_metrics.json"))
        rows = load_jsonl(run / "outputs.jsonl")
        assert rows == load_jsonl(run / "outputs.checkpoint.jsonl"), arm
        assert [row["id"] for row in rows] == [row["id"] for row in questions], arm
        assert len(rows) == len(manifest["per_item"]) == metric["items"] == 25, arm
        assert manifest["split"] == "dev" and manifest["seed"] == 13
        assert manifest["split_hash"] == digest(questions_path)
        assert manifest["config_hash"] == sha256_text(canonical_json(config))
        assert manifest["model"] == config["model"]
        assert manifest["decoding"] == config["decoding"]
        assert summary == manifest["summary"] == summarize(rows, config["id"], "dev", 13)
        recomputed = evaluate(run, qrels_path, questions_path)
        assert {k: v for k, v in metric.items() if k != "provenance"} == recomputed, arm
        assert metric["overall"]["correct_answer"] is None
        assert metric["content_assessment"]["status"] == "not_assessed"
        for path, expected in metric["provenance"].items():
            assert digest(ROOT / path) == expected, (arm, path)
        for row, question, item in zip(rows, questions, manifest["per_item"], strict=True):
            for field in ("id", "question", "slice", "answerable", "travel_date"):
                assert row[field] == question[field], (arm, field)
            assert row["config_id"] == config["id"] and row["seed"] == 13
            for field in ("id", "slice", "prompt_tokens", "output_tokens", "latency_ms"):
                assert row[field] == item[field], (arm, field)
            assert item["parse_ok"] == (row["parse_error"] is None)
            assert item["verdict"] == (row["output"] or {}).get("verdict")
        ids = list(dict.fromkeys([config["prompt"], *config.get("prompt_modules", []),
                                 config.get("format_repair_prompt", "format_repair")]))
        assert manifest["prompt_hashes"] == prompt_hashes(ROOT / "prompts", ids)
        assert manifest["index_hash"] == _index_hash(ROOT / "data/indexes/index_manifest.json", config)
        for key in ("id", "revision", "tokenizer_revision", "quantization", "dtype", "thinking"):
            assert config["model"][key] == registry["canonical"][key]
        model_path = Path(config["model"]["local_path"])
        for name, expected in manifest["checkpoint_model_sha256"].items():
            assert digest(model_path / name) == expected, (arm, name)
        assert manifest["registered_model_sha256"] == registry["canonical"]["sha256"]
        for name, expected in registry["canonical"]["sha256"].items():
            assert digest(model_path / name) == expected
        if "checkpoint_reranker_sha256" in manifest:
            reranker = Path(config["retrieval"]["reranker_model"])
            for name, expected in manifest["checkpoint_reranker_sha256"].items():
                assert digest(reranker / name) == expected
            for name, expected in registry["reranker"]["sha256"].items():
                assert digest(reranker / name) == expected
        if config.get("adapter", {}).get("enabled"):
            adapter = ROOT / config["adapter"]["path"]
            trained = read(adapter / "adapter_manifest.json")
            assert digest(adapter / "adapter_model.safetensors") == manifest["adapter_hash"] == trained["adapter_hash"]
            assert digest(adapter / "adapter_config.json") == manifest["checkpoint_adapter_config_sha256"]
            assert digest(ROOT / trained["dataset"]) == trained["dataset_hash"]
            assert trained["base_model"] in {config["model"]["id"], str(model_path)}
            assert trained["revision"] == config["model"]["revision"]
        else:
            assert manifest["adapter_hash"] is None
        assert not manifest["runtime_files_missing"]
        runtime_deltas = [path for path, expected in manifest["runtime_file_sha256"].items()
                          if digest(ROOT / path) != expected]
        if arm not in {"B0", "B1", "B2"}:
            assert not runtime_deltas, (arm, runtime_deltas)
        profile = manifest["profile"]
        assert profile["cuda_peak_allocated_mib"] > 0
        present = [row for row in rows if row.get("raw_output")]
        terms = [row["answer_attempts"][0]["answer"]["termination"]
                 if row.get("answer_attempts") else row["answer_termination"] for row in present]
        rerank_calls = sum(row.get("rerank_calls", row.get("retrieval_trace", {}).get("rerank_calls", 0))
                           for row in rows)
        calls = [call for row in rows for call in row.get("tool_calls", [])]
        plans = [plan for row in rows for plan in row.get("tool_plan_trace", [])]
        answer_prompt_lengths = [row["answer_attempts"][0]["answer"]["prompt_tokens"]
                                 for row in rows if row.get("answer_attempts")]
        records.append({
            "arm": arm, "run": str(run.relative_to(ROOT)), "items": len(rows),
            "raw_answers_present": len(present),
            "raw_answer_schema_valid": sum(raw_schema_valid(row["raw_output"], SCHEMA_PATH) for row in present),
            "answer_EOS": sum(bool(term["ended_with_eos"]) for term in terms),
            "format_repairs": summary["format_repairs"], "normalized_items": summary["normalized_items"],
            "verdict": {key: metric["overall"][key] for key in
                        ("answerable_answered", "correct_abstain", "false_refusal", "false_answer", "parse_failures")},
            "retrieval_and_citations": {key: metric["overall"][key] for key in
                                        ("evidence_recall", "citation_precision", "citation_recall")},
            "factual_correctness": None, "profile": profile,
            "generation_mean_ms": summary["mean_latency_ms"],
            "generation_p95_ms": summary["p95_latency_ms"],
            "total_prompt_tokens": summary["total_prompt_tokens"],
            "total_output_tokens": summary["total_output_tokens"],
            "reranker_calls": rerank_calls, "stages": stage_audit(rows),
            "tools": {"items_with_calls": sum(bool(row.get("tool_calls")) for row in rows),
                      "calls": len(calls), "planning_rounds": len(plans),
                      "statuses": dict(Counter(call["status"] for call in calls)),
                      "empty_search_results": sum(call.get("result", {}).get("count") == 0
                                                  for call in calls),
                      "rejected_not_allowed": sum(len(plan["rejected_not_allowed"]) for plan in plans),
                      "over_budget_proposals": sum(plan["over_budget_proposals"] for plan in plans)},
            "answer_prompt_tokens": {"min": min(answer_prompt_lengths),
                                     "mean": sum(answer_prompt_lengths) / len(answer_prompt_lengths),
                                     "max": max(answer_prompt_lengths)} if answer_prompt_lengths else None,
            "abstain_provenance": [{"id": row["id"], **row["decision_provenance"]}
                                   for row in rows if row["output"]["verdict"] == "abstain"],
            "runtime_differences_from_current": runtime_deltas,
        })
        configs[arm], manifests[arm], outputs[arm] = config, manifest, rows
        for name in ("outputs.jsonl", "outputs.checkpoint.jsonl", "config.resolved.yaml",
                     "manifest.json", "summary.json", "answer_metrics.json"):
            path = run / name
            sources[str(path.relative_to(ROOT))] = digest(path)
        assert yaml.safe_load((run / "config.resolved.yaml").read_text()) == config

    controls = []
    allowed = {("B4", "B5"): {"adapter", "training", "id", "name", "parent"},
               ("B4", "A3"): {"id", "verification.enabled"},
               ("B4", "A6"): {"id", "planner.enabled"},
               ("B6", "A5"): {"id", "tools.enabled"},
               ("B4", "A7"): {"id", "budget.max_context_tokens"}}
    for (left, right), permitted in allowed.items():
        delta = differences(configs[left], configs[right])
        assert all(item["field"] in permitted or item["field"].split(".")[0] in permitted
                   for item in delta), (left, right)
        assert manifests[left]["runtime_file_sha256"] == manifests[right]["runtime_file_sha256"]
        controls.append({"left": left, "right": right, "config_differences": delta,
                         "same_runtime_hashes": True,
                         "same_retrieved_ids": sum(a["retrieved_passage_ids"] == b["retrieved_passage_ids"]
                                                   for a, b in zip(outputs[left], outputs[right], strict=True)),
                         "same_verdict": sum(a["output"]["verdict"] == b["output"]["verdict"]
                                             for a, b in zip(outputs[left], outputs[right], strict=True))})
    replay = []
    for arm in ("B4", "B5"):
        row = next(row for row in outputs[arm] if row["id"] == "q085")
        initial = extract_json(row["raw_output"])
        saved = row["answer_attempts"][0]["verifier"]
        with patch("wikiwisata.experiments.stages.verifier.generate", return_value=Generation(**saved)):
            verified, _ = verify_claims(row["question"], copy.deepcopy(initial),
                                        "offline replay; generator mocked", configs[arm], 13)
        assert verified == initial
        replay.append({"arm": arm, "id": "q085", "invalid_verifier_leaves_claims_unchanged": True,
                       "inference_calls": 0, "inherited_statuses": [c["status"] for c in initial["claims"]]})
        ambiguous = next(row for row in outputs[arm] if row["id"] == "q088")
        parsed_verifier = extract_json(ambiguous["verifier_raw"])
        replay.append({"arm": arm, "id": "q088", "kind": "cap_hit_with_extractable_prefix",
                       "selected_verifier_statuses": [c["status"] for c in parsed_verifier["claims"]],
                       "final_statuses": [c["status"] for c in ambiguous["output"]["claims"]],
                       "scope": "parser behavior only; no independent factual label"})
    baseline = read(root / "integrity_baseline.json")
    for kind in ("sidecars", "historical_source_files"):
        for path, expected in baseline[kind].items():
            assert digest(ROOT / path) == expected, path
    return {"status": "verified_with_limitations", "scope": "11 dev arms, seed 13; no factual grading or test tuning",
            "worker": read(root / "continuation_result.json"), "arms": records,
            "controls": controls, "offline_verifier_replay": replay,
            "integrity": {"sidecars": len(baseline["sidecars"]),
                          "historical_source_files": len(baseline["historical_source_files"])},
            "source_sha256": sources,
            "limitations": ["Single dev seed; final repeatability remains incomplete.",
                            "B0-B2 runtime predates three offload-related source changes; hashes differ from B3 onward.",
                            "A3 resumed after 10 items; profile is final segment only, not full-run peak or duration.",
                            "Answer schema compliance does not imply verifier success, entailment or factual correctness.",
                            "B4/B5 q085 invalid verifier silently preserves pre-verifier claim statuses.",
                            "B6 parent remains provisional; B4/B6 also differ in answer prompt.",
                            "tool_plan prompt was not fingerprinted in saved B6 manifest.",
                            "Planner/evidence/tool termination and earlier evidence attempts unavailable.",
                            "generation p95 excludes retrieval and offload; not end-to-end p95.",
                            "A7 budget uses character heuristic, not a hard tokenizer budget.",
                            "Factual/temporal/red-team/OOD grading and custody remain BLOCKED_HUMAN."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.root.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as handle:
        handle.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(f"Verified {len(result['arms'])} arms; integrity {result['integrity']}")


if __name__ == "__main__":
    main()
