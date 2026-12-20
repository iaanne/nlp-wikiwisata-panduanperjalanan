"""Check a repair-only prompt change on three complete dev JSON failures."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

import torch

from wikiwisata.experiments.config import load_config
from wikiwisata.experiments.generate import generate
from wikiwisata.experiments.manifest import sha256_file, sha256_text
from wikiwisata.experiments.parse import (
    extract_json,
    parse_answer_with_normalization,
    raw_schema_valid,
)
from wikiwisata.experiments.pipeline import SCHEMA_PATH, fill_template

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(4)
    path = ROOT / "artifacts/ian/eval/decoding_20261213/b2_caps/arm_512.jsonl"
    rows = {row["id"]: row for row in map(json.loads, path.read_text().splitlines())}
    cfg = load_config(
        ROOT / "artifacts/ian/eval/continuation_20261213/qwen3_dev_configs/b2.yaml"
    )
    cfg["decoding"]["max_new_tokens"] = 512
    template = ROOT / "prompts/modules/format_repair_v2.0.txt"
    protocol = {"source_sha256": sha256_file(path), "template_sha256": sha256_file(template),
                "config": cfg, "ids": ["q024", "q038", "q088"], "seed": 13}
    (args.output / "protocol.json").write_text(json.dumps(protocol, indent=2) + "\n")
    for item_id in protocol["ids"]:
        raw = rows[item_id]["raw_output"]
        original = extract_json(raw)
        _, normalized = parse_answer_with_normalization(raw, SCHEMA_PATH)
        assert normalized and not raw_schema_valid(raw, SCHEMA_PATH)
        prompt = fill_template(template.read_text(), {
            "raw_output": raw, "error": ", ".join(normalized),
        })
        generation = generate(prompt, cfg, 13)
        (args.output / f"{item_id}.generation.json").write_text(
            json.dumps(asdict(generation), ensure_ascii=False, indent=2) + "\n",
        )
        strict = raw_schema_valid(generation.text, SCHEMA_PATH)
        parse_error = None
        try:
            recovered = extract_json(generation.text)
        except ValueError as error:
            recovered = {}
            parse_error = str(error)
        report = {
            "id": item_id, "prompt_sha256": sha256_text(prompt),
            "generation": asdict(generation), "strict": strict, "parse_error": parse_error,
            "answer_preserved": original["answer"] == recovered.get("answer"),
            "claims_preserved": original["claims"] == recovered.get("claims"),
            "verdict_preserved": original["verdict"] == recovered.get("verdict"),
            "citations_before": original["citations"],
            "citations_after": recovered.get("citations"),
        }
        (args.output / f"{item_id}.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        )
        print(item_id, strict, report["answer_preserved"], report["claims_preserved"], flush=True)


if __name__ == "__main__":
    main()
