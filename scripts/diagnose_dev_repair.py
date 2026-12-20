"""Two isolated repair calls on one existing dev failure; no retrieval, test tuning or main config edits."""
from __future__ import annotations

import argparse
import json
from copy import deepcopy
from dataclasses import asdict
from pathlib import Path

import torch
import yaml

from scripts.audit_red_team_parse import inspect_text
from wikiwisata.experiments.adaptive import _fill
from wikiwisata.experiments.generate import generate, load_model
from wikiwisata.experiments.manifest import sha256_file, sha256_text
from wikiwisata.experiments.prompt_manager import prompt_hashes, read_prompt

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "artifacts/ian/runs/B4-Q3-NF4-DEV-dev-13-20261212T095940Z"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--question", default="q038")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    questions = [json.loads(l) for l in (ROOT / "data/benchmark/questions_dev.jsonl").read_text().splitlines()]
    if args.question not in {r["id"] for r in questions}:
        parser.error("Question must belong to the registered dev split.")
    manifest = json.loads((RUN / "manifest.json").read_text())
    config = yaml.safe_load((RUN / "config.resolved.yaml").read_text())
    assert not config["adapter"]["enabled"]
    row = next(r for r in map(json.loads, (RUN / "outputs.jsonl").read_text().splitlines()) if r["id"] == args.question)
    if not row.get("parse_error") or not row.get("repair_error"):
        parser.error("Question must be an existing dev repair failure.")
    prompt = _fill(read_prompt(ROOT / "prompts", "format_repair"),
                   {"error": row["repair_error"], "raw_output": row["raw_output"]})
    # Explicitly reconstruct only the repair stage, not the retrieval/planner pipeline.
    torch.set_num_threads(4)
    torch.cuda.reset_peak_memory_stats()
    _tokenizer, model = load_model(config)
    devices = sorted({str(p.device) for p in model.parameters()})
    if devices != ["cuda:0"]:
        raise RuntimeError(f"Diagnostic requires fully GPU-resident model, found {devices}")
    evidence = {"scope": "single dev repair-stage diagnostic; not benchmark or content grading",
                "id": args.question, "seed": manifest["seed"], "prompt": prompt,
                "prompt_sha256": sha256_text(prompt), "model_devices": devices,
                "repair_prompt_hash": prompt_hashes(ROOT / "prompts", ["format_repair"]),
                "sources": {str(p.relative_to(ROOT)): sha256_file(p) for p in
                            [RUN / "outputs.jsonl", RUN / "config.resolved.yaml", RUN / "manifest.json",
                             ROOT / "src/wikiwisata/experiments/generate.py"]},
                "historical_raw_output": row["repair_raw_output"], "arms": []}
    for cap in (192, 384):
        arm = deepcopy(config)
        arm["decoding"]["max_new_tokens"] = cap
        generation = generate(prompt, arm, seed=manifest["seed"])
        result = {"config": arm, "generation": asdict(generation),
                  "parse": inspect_text(generation.text),
                  "matches_historical_repair": generation.text == row["repair_raw_output"]}
        evidence["arms"].append(result)
        (args.out / f"cap_{cap}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
        print(f"cap={cap} tokens={generation.output_tokens} stop={generation.termination} parse={result['parse']['parse_ok']}", flush=True)
    evidence["cuda_peak_allocated_mib"] = torch.cuda.max_memory_allocated() / 2**20
    evidence["cuda_peak_reserved_mib"] = torch.cuda.max_memory_reserved() / 2**20
    (args.out / "diagnostic.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2)+'\n')


if __name__ == "__main__":
    main()
