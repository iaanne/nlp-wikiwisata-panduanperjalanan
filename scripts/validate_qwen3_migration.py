"""Run isolated Qwen3 dev prompt checks using the existing pipeline."""

from __future__ import annotations

import argparse
import copy
import gc
import json
import os
import time
from pathlib import Path
from unittest.mock import patch

import torch

from wikiwisata.experiments import pipeline
from wikiwisata.experiments.config import load_config
from wikiwisata.experiments.manifest import sha256_file
from wikiwisata.experiments.parse import raw_schema_valid

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "artifacts/ian/eval/continuation_20261213/qwen3_dev_runs"
IDS = ("q024", "q031", "q038", "q088", "q092", "q108")

SCHEMA_INSTRUCTION = """
Kontrak keluaran ringkas untuk giliran ini:
Tulis JSON minified satu baris. Jawab paling banyak dua kalimat yang langsung
menjawab semua bagian pertanyaan. Pecah menjadi paling banyak tiga klaim pendek.
evidence_ids harus array string berisi passage_id persis dari passage.
Isi citations dengan [] karena sistem mengisinya dari evidence_ids.
Jangan mencetak ulang objek metadata passage atau membuat blok citation.
Isi tool_calls dengan [].
Field wajib answer, claims, citations, verdict, abstain_reason, tool_calls, meta.
meta harus memuat config_id, prompt_id, prompt_version sebagai string.
Status klaim hanya supported, unknown, contradicted dan verdict hanya answered, abstain.
"""

POLICY_INSTRUCTION = """
Bila tidak ada passage, fakta geografis, bahasa, sejarah atau budaya yang Anda
ketahui dengan yakin boleh dijawab dari pengetahuan sendiri. Tandai klaim itu
unknown dan evidence_ids []. Ketiadaan passage sendiri bukan alasan menolak
fakta stabil. Untuk harga atau jadwal terkini tetap abstain tanpa bukti.
"""


def write(path: Path, data) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    temporary.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--arm", choices=("schema", "b1_schema", "policy"), required=True)
    parser.add_argument("--all-dev", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(4)
    b1 = args.arm in ("b1_schema", "policy")
    name = "b1" if b1 else "b2"
    config = load_config(
        ROOT / f"artifacts/ian/eval/continuation_20261213/qwen3_dev_configs/{name}.yaml"
    )
    config["decoding"]["max_new_tokens"] = 512
    config["decoding"]["top_k"] = 20
    questions = pipeline.load_split("dev")
    if not args.all_dev:
        by_id = {row["id"]: row for row in questions}
        questions = [by_id[item_id] for item_id in IDS]
    baseline_dir = next(BASELINE.glob(f"{name.upper()}-Q3-NF4-DEV-dev-13-*"))
    previous = {
        row["id"]: row
        for row in map(json.loads, (baseline_dir / "outputs.jsonl").read_text().splitlines())
    }
    retriever = pipeline._retriever_for_config(config)
    passages = {
        row["id"]: pipeline.search(retriever, config, row) if retriever else []
        for row in questions
    }
    for item_id, selected in passages.items():
        if [p["passage_id"] for p in selected] != previous[item_id]["retrieved_passage_ids"]:
            raise ValueError(f"Historical retrieval changed: {item_id}")
    if retriever:
        retriever._encoder = None
        gc.collect()
        torch.cuda.empty_cache()

    suffix = SCHEMA_INSTRUCTION + (POLICY_INSTRUCTION if args.arm == "policy" else "")
    original = pipeline.read_prompt
    prompt_text = original(pipeline.PROMPTS_DIR, config["prompt"]) + "\n" + suffix
    protocol = {
        "arm": args.arm, "ids": [row["id"] for row in questions], "seed": 13,
        "config": config, "suffix": suffix,
        "baseline_outputs_sha256": sha256_file(baseline_dir / "outputs.jsonl"),
        "prompt_text": prompt_text,
        "comparison": "explicit stable-fact instruction appended after the schema contract"
            if args.arm == "policy" else "schema suffix at fixed cap 512",
        "runtime_file_sha256": {
            str(path.relative_to(ROOT)): sha256_file(path)
            for path in sorted((ROOT / "src/wikiwisata").rglob("*.py"))
        },
    }
    write(args.output / "protocol.json", protocol)
    rows = []
    torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    with (args.output / "outputs.jsonl").open("x") as stream:
        def save(row):
            rows.append(row)
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
            print(row["id"], row["parse_error"] is None, flush=True)

        def read(directory, prompt_id):
            return prompt_text if prompt_id == config["prompt"] else original(directory, prompt_id)

        with patch.object(pipeline, "read_prompt", side_effect=read):
            result = pipeline.run_items(
                copy.deepcopy(config), questions, 13, retriever=retriever,
                free_retriever=True, split="dev", on_item=save,
            )
    write(args.output / "summary.json", {
        **result["summary"],
        "raw_initial_valid": sum(raw_schema_valid(r["raw_output"], pipeline.SCHEMA_PATH) for r in rows),
        "raw_selected_valid": sum(raw_schema_valid(
            r["repair_raw_output"] or r["raw_output"], pipeline.SCHEMA_PATH,
        ) for r in rows),
        "initial_eos": sum(r["answer_termination"]["ended_with_eos"] for r in rows),
        "all_attempt_tokens": sum(r["output_tokens"] + r["repair_output_tokens"] for r in rows),
        "wall_seconds": time.perf_counter() - started,
        "cuda_peak_allocated_mib": torch.cuda.max_memory_allocated() / 2**20,
        "cuda_peak_reserved_mib": torch.cuda.max_memory_reserved() / 2**20,
    })


if __name__ == "__main__":
    main()
