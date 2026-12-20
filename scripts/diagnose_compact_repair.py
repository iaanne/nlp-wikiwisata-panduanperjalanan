"""Observe compact JSON repair on three previously failed Qwen3 NF4 dev inputs."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict
from pathlib import Path

import torch
import yaml

from scripts.audit_red_team_parse import inspect_text
from scripts.diagnose_dev_repair import ROOT, RUN
from wikiwisata.experiments.generate import generate, load_model
from wikiwisata.experiments.manifest import sha256_file, sha256_text
from wikiwisata.experiments.parse import parse_answer_with_normalization

COMPACT_INSTRUCTION = """Perbaiki format output berikut. Tulis satu objek JSON minified (satu baris,
tanpa spasi antar-field, tanpa markdown). Pertahankan persis teks dan nilai utuh
dari input; jangan menambah fakta, mengubah verdict, atau membuat ID sitasi baru.
Gunakan field answer, claims, citations, verdict, abstain_reason, tool_calls, meta.
Jika nilai sumber belum selesai, jangan menebak kelanjutannya.
"""
PASSAGE_ID = re.compile(r"\b\d+:\d+:(?:fixed|section|listing|hierarchical):\d+(?::\d+)?\b")
QUESTION_IDS = ("q038", "q088", "q108")


def answer_field(raw: str) -> str | None:
    match = re.match(r'\s*(?:```(?:json)?\s*)?\{\s*"answer"\s*:\s*', raw)
    if match is None:
        return None
    try:
        value, _ = json.JSONDecoder().raw_decode(raw[match.end():])
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, str) else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)

    source_paths = [RUN / name for name in ("manifest.json", "config.resolved.yaml", "outputs.jsonl")]
    manifest = json.loads(source_paths[0].read_text())
    config = yaml.safe_load(source_paths[1].read_text())
    assert manifest["split"] == "dev" and manifest["seed"] == 13
    assert config["decoding"]["max_new_tokens"] == 192 and not config["adapter"]["enabled"]
    rows = {row["id"]: row for row in map(json.loads, source_paths[2].read_text().splitlines())}
    assert all(rows[q]["parse_error"] and rows[q]["repair_error"] for q in QUESTION_IDS)

    torch.set_num_threads(4)
    torch.cuda.reset_peak_memory_stats()
    _, model = load_model(config)
    assert {str(parameter.device) for parameter in model.parameters()} == {"cuda:0"}
    items = []
    for q_id in QUESTION_IDS:
        row = rows[q_id]
        raw = row["raw_output"]
        prompt = f"{COMPACT_INSTRUCTION}\nKesalahan: {row['repair_error']}\nOutput:\n{raw}"
        generation = generate(prompt, config, seed=manifest["seed"])
        parse = inspect_text(generation.text)
        recovered, _ = parse_answer_with_normalization(
            generation.text, ROOT / "schemas/answer.schema.json"
        ) if parse["parse_ok"] else ({}, [])
        original_answer = answer_field(raw)
        item = {
            "id": q_id, "slice": row["slice"], "prompt_sha256": sha256_text(prompt),
            "source_complete_answer": original_answer, "recovered_answer": recovered.get("answer"),
            "exact_answer_match": original_answer == recovered.get("answer")
            if original_answer is not None and parse["parse_ok"] else None,
            "new_passage_ids_in_raw": sorted(
                set(PASSAGE_ID.findall(generation.text)) - set(PASSAGE_ID.findall(raw))
            ),
            "parse": parse, "generation": asdict(generation),
        }
        items.append(item)
        (args.out / f"{q_id}.json").write_text(json.dumps(item, ensure_ascii=False, indent=2)+"\n")
        print(q_id, generation.output_tokens, parse["parse_ok"], item["exact_answer_match"], flush=True)

    evidence = {
        "scope": "isolated prompt diagnostic on selected dev failures at fixed cap 192",
        "instruction": COMPACT_INSTRUCTION,
        "seed": manifest["seed"],
        "inputs_sha256": {str(p.relative_to(ROOT)): sha256_file(p) for p in source_paths},
        "items": items,
        "cuda_peak_allocated_mib": round(torch.cuda.max_memory_allocated() / 2**20, 2),
        "cuda_peak_reserved_mib": round(torch.cuda.max_memory_reserved() / 2**20, 2),
    }
    (args.out / "diagnostic.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2)+"\n")


if __name__ == "__main__":
    main()
