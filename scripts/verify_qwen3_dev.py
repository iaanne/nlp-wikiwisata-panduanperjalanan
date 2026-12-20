"""Verifikasi pasangan dev yang sudah selesai tanpa memanggil model."""
from __future__ import annotations

import json
from pathlib import Path

import yaml

from wikiwisata.evaluation.answer_metrics import load_jsonl
from wikiwisata.experiments.config import load_config
from wikiwisata.experiments.harness import _index_hash
from wikiwisata.experiments.manifest import canonical_json, sha256_file, sha256_text
from wikiwisata.experiments.pipeline import summarize
from wikiwisata.experiments.prompt_manager import prompt_hashes

ROOT = Path(__file__).resolve().parents[1]
RUN_NAMES = (
    "B4-Q3-NF4-DEV-dev-13-20261212T095940Z",
    "B5-Q3-NF4-DEV-dev-13-20261212T101038Z",
)


def main():
    questions = load_jsonl(ROOT / "data/benchmark/questions_dev.jsonl")
    configs, manifests, arms, failures = [], [], [], []
    for name in RUN_NAMES:
        run = ROOT / "artifacts/ian/runs" / name
        outputs = load_jsonl(run / "outputs.jsonl")
        manifest = json.loads((run / "manifest.json").read_text())
        config = yaml.safe_load((run / "config.resolved.yaml").read_text())
        metrics = json.loads((run / "answer_metrics.v2.json").read_text())
        summary = json.loads((run / "summary.json").read_text())
        profile = json.loads((run / "profile.json").read_text())
        assert config == load_config(ROOT / manifest["config_path"])
        assert sha256_text(canonical_json(config)) == manifest["config_hash"]
        assert summarize(outputs, config["id"], "dev", 13) == summary == manifest["summary"]
        assert [o["id"] for o in outputs] == [q["id"] for q in questions]
        assert metrics["items"] == len(manifest["per_item"]) == summary["items"] == 25
        for output, question, item in zip(outputs, questions, manifest["per_item"], strict=True):
            for key in ("id", "question", "answerable", "slice", "travel_date"):
                assert output[key] == question[key]
            assert output["config_id"] == config["id"] and output["seed"] == 13
            assert item["id"] == output["id"]
            for key in ("latency_ms", "prompt_tokens", "output_tokens"):
                assert item[key] == output[key]
            assert item["parse_ok"] == (output["parse_error"] is None)
            assert item["verdict"] == (output["output"] or {}).get("verdict")
            if output["parse_error"] is not None:
                failures.append({"run": name, "id": output["id"], "slice": output["slice"],
                                 "parse_error": output["parse_error"],
                                 "raw_output": output["raw_output"],
                                 "repair_error": output["repair_error"],
                                 "repair_raw_output": output["repair_raw_output"]})
        prompt_ids = list(dict.fromkeys([config["prompt"], *config.get("prompt_modules", [])]))
        assert prompt_hashes(ROOT / "prompts", prompt_ids) == manifest["prompt_hashes"]
        assert _index_hash(ROOT / "data/indexes/index_manifest.json", config) == manifest["index_hash"]
        assert sha256_file(ROOT / "data/benchmark/questions_dev.jsonl") == manifest["split_hash"]
        assert summary["parse_failures"] == metrics["overall"]["parse_failures"]
        adapter = config["adapter"]
        if adapter["enabled"]:
            directory = ROOT / adapter["path"]
            trained = json.loads((directory / "adapter_manifest.json").read_text())
            assert sha256_file(directory / "adapter_model.safetensors") == trained["adapter_hash"] == manifest["adapter_hash"]
            assert sha256_file(ROOT / trained["dataset"]) == trained["dataset_hash"]
            assert trained["base_model"] == manifest["model"]["id"]
            assert trained["revision"] == manifest["model"]["revision"]
        else:
            assert manifest["adapter_hash"] is None
        assert profile["cuda_peak_allocated_mib"] > 0
        arms.append({"run": name, "summary": summary, "metrics": metrics["overall"], "profile": profile})
        configs.append({k: v for k, v in config.items() if k not in {"id", "name", "adapter", "training"}})
        manifests.append(manifest)
    assert configs[0] == configs[1]
    for key in ("model", "prompt_hashes", "index_hash", "split", "split_hash", "seed", "decoding"):
        assert manifests[0][key] == manifests[1][key]
    result = {"status": "verified", "scope": "dev seed 13; bukan penilaian fakta atau pembekuan model final",
              "arms": arms, "parse_failure_ids": sorted({x["id"] for x in failures})}
    (ROOT / "artifacts/ian/eval/qwen3_dev_verified.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    (ROOT / "artifacts/ian/eval/qwen3_dev_parse_failures.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in failures))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
