"""Audit the saved B1 dev decisions and optionally isolate the few-shot block."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from scripts.diagnose_b2_decoding import PREVIOUS, SEED, digest, write_json
from wikiwisata.evaluation.decision_provenance import decision_provenance
from wikiwisata.experiments import pipeline
from wikiwisata.experiments.config import load_config
from wikiwisata.experiments.generate import generate, load_model
from wikiwisata.experiments.parse import raw_schema_valid
from wikiwisata.experiments.prompt_manager import get_entry, read_prompt, render_few_shot

RUN = PREVIOUS / "qwen3_dev_runs/B1-Q3-NF4-DEV-dev-13-20261212T190735Z"
CONFIG = PREVIOUS / "qwen3_dev_configs/b1.yaml"
# Two stable-fact refusals, a schedule refusal, a no-evidence price
# refusal, and the sole answered example. Selection predates generation.
IDS = ("q031", "q037", "q048", "q085", "q092")
PROMPT_ID = "b1_structured_abstain"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--remove-examples", action="store_true")
    args = parser.parse_args()
    source = RUN / "outputs.jsonl"
    rows = {row["id"]: row for row in map(json.loads, source.read_text().splitlines())}
    config = load_config(CONFIG)
    template = read_prompt(pipeline.PROMPTS_DIR, PROMPT_ID)
    entry = get_entry(pipeline.PROMPTS_DIR, PROMPT_ID)
    example_file = pipeline.PROMPTS_DIR / entry["few_shot"]
    args.output.mkdir(parents=True, exist_ok=False)
    per_item = []
    for row in rows.values():
        provenance = decision_provenance(row)
        per_item.append({
            "id": row["id"], "answerable": row["answerable"], "slice": row["slice"],
            **provenance, "strict": raw_schema_valid(row["raw_output"], pipeline.SCHEMA_PATH),
            "abstain_reason": (row["output"] or {}).get("abstain_reason"),
            "stopped_with_eos": row["answer_termination"]["ended_with_eos"],
            "retrieved_count": len(row["retrieved_passage_ids"]),
        })
    write_json(args.output / "saved_audit.json", {
        "source_sha256": digest(source),
        "config_sha256": digest(CONFIG),
        "few_shot_sha256": digest(example_file),
        "few_shot_verdict_counts": Counter(
            json.loads(line)["output"]["verdict"] for line in example_file.read_text().splitlines()
        ),
        "origin_counts": Counter(
            item["origin"] for item in per_item if item["final_verdict"] == "abstain"
        ),
        "per_item": per_item,
    })
    if not args.remove_examples:
        return
    examples = render_few_shot(
        example_file, prompt_id=PROMPT_ID, prompt_version=entry["version"],
        config_id=config["id"],
    )
    tokenizer, _ = load_model(config)
    dev = {row["id"]: row for row in pipeline.load_split("dev")}
    for item_id in IDS:
        item, reference = dev[item_id], rows[item_id]
        fields = {
            "question": item["question"], "travel_date": item.get("travel_date", ""),
            "passages": pipeline.format_passages([]), "examples": examples,
        }
        standard_prompt = pipeline.fill_template(template, fields)
        standard_chat = tokenizer.apply_chat_template(
            [{"role": "user", "content": standard_prompt}],
            tokenize=False, add_generation_prompt=True,
        )
        if len(tokenizer(standard_chat)["input_ids"]) != reference["prompt_tokens"]:
            raise ValueError(f"Historical input length not reproduced: {item_id}")
        # Render the baseline as a provenance check; reuse its existing output.
        changed_prompt = pipeline.fill_template(template, {**fields, "examples": ""})
        result = generate(changed_prompt, config, SEED)
        write_json(args.output / f"{item_id}.json", {
            "id": item_id,
            "only_change": "rendered examples replaced with empty string",
            "historical_verdict": decision_provenance(reference)["final_verdict"],
            "historical_prompt_tokens": reference["prompt_tokens"],
            "historical_rendered_prompt_sha256": hashlib.sha256(
                standard_prompt.encode()
            ).hexdigest(),
            "changed_prompt_tokens": result.prompt_tokens,
            "changed_output_tokens": result.output_tokens,
            "changed_verdict": decision_provenance(
                {"raw_output": result.text}
            )["answer_model_explicit_verdict"],
            "changed_strict": raw_schema_valid(result.text, pipeline.SCHEMA_PATH),
            "raw_output": result.text,
            "termination": result.termination,
            "latency_ms": result.latency_ms,
        })


if __name__ == "__main__":
    main()
