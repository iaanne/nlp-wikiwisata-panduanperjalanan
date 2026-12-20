"""Compare answer/repair output caps on a fixed, failure-enriched B2 dev subset."""

from __future__ import annotations

import argparse
import copy
import gc
import hashlib
import json
import statistics
import time
from importlib.metadata import version
from pathlib import Path
from unittest.mock import patch

import torch

from wikiwisata.experiments import pipeline
from wikiwisata.experiments.config import load_config
from wikiwisata.experiments.generate import generate, load_model
from wikiwisata.experiments.parse import parse_answer_with_normalization, raw_schema_valid
from wikiwisata.experiments.prompt_manager import read_prompt

PREVIOUS = Path("artifacts/ian/eval/continuation_20261213")
SOURCE = PREVIOUS / "qwen3_dev_runs/B2-Q3-NF4-DEV-dev-13-20261212T190937Z"
CONFIG = PREVIOUS / "qwen3_dev_configs/b2.yaml"
# First and last failing easy items, both failing multi-hop, first answered
# control and first no-evidence control in the original dev order.
IDS = ("q024", "q031", "q038", "q088", "q092", "q108")
CAPS = (192, 384, 512)
SEED = 13


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path: Path, value) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    temporary.replace(path)


def raw_metrics(row: dict) -> dict:
    initial = row["raw_output"]
    repair = row["repair_raw_output"]
    return {
        "id": row["id"],
        "initial_strict": raw_schema_valid(initial, pipeline.SCHEMA_PATH),
        "final_strict": raw_schema_valid(repair or initial, pipeline.SCHEMA_PATH),
        "normalized_parser_pass": row["parse_error"] is None,
        "required_normalization": bool(row["normalized"]),
        "initial_eos": row["answer_termination"]["ended_with_eos"],
        "repair_eos": row["repair_termination"]["ended_with_eos"] if repair else None,
        "thinking_tags": any(
            tag in raw for raw in (initial, repair or "") for tag in ("<think>", "</think>")
        ),
        "repair_verbatim": repair == initial if repair is not None else None,
    }


def arm_metrics(result: dict, elapsed: float) -> dict:
    rows = result["items"]
    metrics = [raw_metrics(row) for row in rows]
    repaired = [row for row in rows if row["format_repair"]]
    counts = {
        key: sum(item[key] is True for item in metrics)
        for key in (
            "initial_strict", "final_strict", "normalized_parser_pass",
            "required_normalization", "initial_eos", "repair_eos", "thinking_tags",
            "repair_verbatim",
        )
    }
    return {
        **counts, "items": len(rows), "repair_count": len(repaired),
        "answer_input_tokens": sum(row["prompt_tokens"] for row in rows),
        "answer_generated_tokens": sum(row["output_tokens"] for row in rows),
        "repair_input_tokens": sum(row["repair_prompt_tokens"] for row in rows),
        "repair_generated_tokens": sum(row["repair_output_tokens"] for row in rows),
        "answer_median_ms": statistics.median(row["latency_ms"] for row in rows),
        "answer_plus_repair_median_ms": statistics.median(
            row["latency_ms"] + row["repair_latency_ms"] for row in rows
        ),
        "repair_total_ms": sum(row["repair_latency_ms"] for row in rows),
        "wall_seconds": round(elapsed, 3),
        "peak_cuda_allocated_mib": torch.cuda.max_memory_allocated() / 2**20,
        "peak_cuda_reserved_mib": torch.cuda.max_memory_reserved() / 2**20,
        "per_item": metrics,
    }


def fixed_input_repair(config: dict, baseline: dict, result: dict, output: Path) -> None:
    """Isolate just the repair budget, freezing the failed 192-token answer."""
    template = read_prompt(pipeline.PROMPTS_DIR, "format_repair")
    for item_id in ("q024", "q088"):
        historical = baseline[item_id]
        reproduced = next(row for row in result["items"] if row["id"] == item_id)
        if reproduced["raw_output"] != historical["raw_output"]:
            raise ValueError(f"Historical answer not reproduced: {item_id}")
        try:
            parse_answer_with_normalization(historical["raw_output"], pipeline.SCHEMA_PATH)
        except Exception as error:  # noqa: BLE001 - match input to the production repair.
            initial_error = f"{type(error).__name__}: {error}"
        else:
            raise ValueError(f"Historical answer now parses: {item_id}")
        prompt = pipeline.fill_template(
            template, {"error": initial_error, "raw_output": historical["raw_output"]},
        )
        for cap in CAPS[1:]:
            control = copy.deepcopy(config)
            control["decoding"]["max_new_tokens"] = cap
            response = generate(prompt, control, seed=SEED)
            parse_error = None
            normalization = []
            try:
                _, normalization = parse_answer_with_normalization(
                    response.text, pipeline.SCHEMA_PATH,
                )
            except Exception as error:  # noqa: BLE001 - preserve raw failure.
                parse_error = f"{type(error).__name__}: {error}"
            write_json(output / f"fixed_repair_{item_id}_{cap}.json", {
                "id": item_id,
                "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
                "input_tokens": response.prompt_tokens,
                "output_tokens": response.output_tokens,
                "latency_ms": response.latency_ms,
                "termination": response.termination,
                "raw_output": response.text,
                "strict": raw_schema_valid(response.text, pipeline.SCHEMA_PATH),
                "normalization": normalization,
                "parse_error": parse_error,
            })


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    previous = SOURCE / "outputs.jsonl"
    historical = {row["id"]: row for row in map(json.loads, previous.read_text().splitlines())}
    by_id = {row["id"]: row for row in pipeline.load_split("dev")}
    items = [by_id[item_id] for item_id in IDS]
    config = load_config(CONFIG)
    retriever = pipeline._retriever_for_config(config)
    passages = {
        item["id"]: pipeline.search(retriever, config, item) for item in items
    }
    for item_id, selected in passages.items():
        ids = [str(passage["passage_id"]) for passage in selected]
        if ids != historical[item_id]["retrieved_passage_ids"]:
            raise ValueError(f"Historical retrieval not reproduced: {item_id}")
    retriever._encoder = None
    gc.collect()
    torch.cuda.empty_cache()
    tokenizer, model = load_model(config)
    parameter_devices = sorted({str(parameter.device) for parameter in model.parameters()})
    if parameter_devices != ["cuda:0"]:
        raise ValueError(f"Expected GPU-only model, got {parameter_devices}")
    probe = [{"role": "user", "content": "Probe template"}]
    rendered = [
        tokenizer.apply_chat_template(
            probe, tokenize=False, add_generation_prompt=True, **kwargs,
        )
        for kwargs in ({}, {"enable_thinking": False}, {"enable_thinking": True})
    ]
    template = tokenizer.chat_template
    eos = model.generation_config.eos_token_id
    write_json(args.output / "protocol.json", {
        "ids": IDS, "caps": CAPS, "seed": SEED, "split": "dev",
        "config": config, "source_sha256": digest(previous),
        "source_manifest_sha256": digest(SOURCE / "manifest.json"),
        "input_sha256": {
            str(path): digest(path) for path in (
                CONFIG, Path(__file__), pipeline.BENCHMARK_DIR / "questions_dev.jsonl",
                pipeline.SCHEMA_PATH, Path(pipeline.__file__),
                Path("src/wikiwisata/experiments/generate.py"),
                Path("prompts/system/b1_structured_abstain_v1.3.txt"),
                Path("prompts/few_shot/b1_examples.jsonl"),
                Path("prompts/modules/format_repair_v1.0.txt"),
            )
        },
        "fixed_passage_ids": {
            item_id: [p["passage_id"] for p in selected]
            for item_id, selected in passages.items()
        },
        "model_generation_config": model.generation_config.to_dict(),
        "tokenizer_template_sha256": hashlib.sha256(template.encode()).hexdigest(),
        "template_mentions_enable_thinking": "enable_thinking" in template,
        "rendered_default_false_true": rendered,
        "think_tags_are_special": {
            tag: tag in tokenizer.all_special_tokens for tag in ("<think>", "</think>")
        },
        "think_tag_token_ids": {
            tag: tokenizer.encode(tag, add_special_tokens=False)
            for tag in ("<think>", "</think>")
        },
        "stop_tokens": dict(zip(eos, tokenizer.convert_ids_to_tokens(eos))),
        "tokenizer_eos": [tokenizer.eos_token_id, tokenizer.eos_token],
        "tokenizer_pad": [tokenizer.pad_token_id, tokenizer.pad_token],
        "tokenizer_added_special_tokens": tokenizer.num_special_tokens_to_add(),
        "gpu": torch.cuda.get_device_name(),
        "parameter_devices": parameter_devices,
        "packages": {name: version(name) for name in ("torch", "transformers", "bitsandbytes")},
    })
    for cap in CAPS:
        arm = copy.deepcopy(config)
        arm["decoding"]["max_new_tokens"] = cap
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        started = time.perf_counter()
        with (args.output / f"arm_{cap}.jsonl").open("x") as checkpoint:
            def save_item(row: dict, *, arm_cap=cap) -> None:
                checkpoint.write(json.dumps(row, ensure_ascii=False) + "\n")
                checkpoint.flush()
                print(f"cap={arm_cap} {row['id']} complete", flush=True)

            with patch.object(pipeline, "search", side_effect=lambda _, __, item: passages[item["id"]]):
                result = pipeline.run_items(
                    arm, items, SEED, retriever=retriever, free_retriever=False,
                    split="dev", on_item=save_item,
                )
        metrics = arm_metrics(result, time.perf_counter() - started)
        if cap == CAPS[0]:
            reference = result
            metrics["exact_historical_answer"] = sum(
                row["raw_output"] == historical[row["id"]]["raw_output"]
                for row in result["items"]
            )
            metrics["exact_historical_repair"] = sum(
                row["repair_raw_output"] == historical[row["id"]]["repair_raw_output"]
                for row in result["items"] if row["format_repair"]
            )
        write_json(args.output / f"metrics_{cap}.json", metrics)
    fixed_input_repair(config, historical, reference, args.output)


if __name__ == "__main__":
    main()
