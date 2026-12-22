# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["ragas==0.4.4", "instructor==1.18.0", "openai==3.74.1"]
# ///
"""Score archived Wikiwisata answers with RAGAS and a local Ollama judge.

Run via uv run --script scripts/evaluate_ragas_faithfulness.py --help.
The report contains sample IDs and scores. It excludes question and answer text.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import math
import os
import random
import time
from collections import defaultdict
from pathlib import Path
from statistics import mean
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "artifacts/ian/eval/ragas_faithfulness.json"
DEFAULT_MODEL = "qwen2.5:7b-instruct-q4_K_M"
RAG_CONFIGS = ("B2", "B3", "B4", "B5", "B6")


def load_run(spec: str, index_cache: dict) -> dict:
    config, separator, filename = spec.partition("=")
    if not separator or config not in RAG_CONFIGS:
        raise ValueError("Use --run B2=PATH/outputs.jsonl (B2 through B6).")
    path = Path(filename)
    manifest = json.loads(path.with_name("manifest.json").read_text(encoding="utf-8"))
    file_hashes = manifest["runtime_file_sha256"]
    contexts = {}
    for name, expected_hash in file_hashes.items():
        if not name.startswith("data/indexes/") or not name.endswith("_chunks.jsonl"):
            continue
        if (name, expected_hash) not in index_cache:
            content = (ROOT / name).read_bytes()
            if hashlib.sha256(content).hexdigest() != expected_hash:
                raise ValueError(f"Archived index hash mismatch: {name}")
            chunks = [json.loads(line) for line in content.splitlines() if line.strip()]
            index_cache[name, expected_hash] = {
                chunk["chunk_id"]: (
                    f"Judul: {chunk['title']}\n"
                    f"Bagian: {chunk.get('section') or ''}\n{chunk['text']}"
                )
                for chunk in chunks
            }
        contexts.update(index_cache[name, expected_hash])
    if not contexts:
        raise ValueError(f"No verified chunk file found in {manifest['run_id']}.")

    content = path.read_bytes()
    entries = [json.loads(line) for line in content.splitlines() if line.strip()]
    if len(entries) != len({row["id"] for row in entries}):
        raise ValueError(f"Duplicate question IDs in {path}.")
    samples = {}
    for row in entries:
        if not (row["config_id"] == config or row["config_id"].startswith(f"{config}-")):
            raise ValueError(f"Config ID {row['config_id']} does not match {config}.")
        if row.get("seed") != manifest["seed"]:
            raise ValueError(f"Invalid seed in {path}.")
        output = row.get("output") or {}
        ids = row.get("retrieved_passage_ids") or []
        answer = (output.get("answer") or "").strip()
        if output.get("verdict") != "answered" or not ids or not answer:
            continue
        samples[row["id"]] = {
            "user_input": row["question"],
            "response": answer,
            "retrieved_contexts": [contexts[passage_id] for passage_id in dict.fromkeys(ids)],
        }
    return {
        "config": config,
        "split": manifest["split"],
        "seed": manifest["seed"],
        "run_id": manifest["run_id"],
        "outputs_sha256": hashlib.sha256(content).hexdigest(),
        "items": len(entries),
        "samples": samples,
    }


def select_questions(runs: list[dict], limit: int) -> dict[str, list[str]]:
    if limit == 0:
        return {run["run_id"]: sorted(run["samples"]) for run in runs}
    by_split_seed = defaultdict(list)
    for run in runs:
        by_split_seed[run["split"], run["seed"]].append(run)
    selected = {}
    for group in by_split_seed.values():
        shared = sorted(set.intersection(*(set(run["samples"]) for run in group)))
        chosen = random.Random(13).sample(shared, min(limit, len(shared)))
        selected.update({run["run_id"]: chosen for run in group})
    return selected


def save_report(path: Path, report: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", dir=path.parent, encoding="utf-8", delete=False) as tmp:
        temporary = Path(tmp.name)
        try:
            json.dump(report, tmp, indent=2, ensure_ascii=False, allow_nan=False)
            tmp.write("\n")
            tmp.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


async def score_runs(args: argparse.Namespace) -> None:
    os.environ["RAGAS_DO_NOT_TRACK"] = "true"
    os.environ["LANGSMITH_TRACING"] = "false"
    from instructor import Mode
    from instructor.core.exceptions import InstructorError
    from openai import AsyncOpenAI, OpenAIError
    from ragas import __version__
    from ragas.llms import llm_factory
    from ragas.metrics.collections import Faithfulness

    index_cache: dict = {}
    runs = [load_run(spec, index_cache) for spec in args.run]
    if len(runs) != len({run["run_id"] for run in runs}):
        raise ValueError("Pass each archived run only once.")
    selected = select_questions(runs, args.limit)
    report = {
        "metric": "ragas_faithfulness",
        "ragas_version": __version__,
        "judge": args.model,
        "sampling": "paired_by_split_and_seed" if args.limit else "all_eligible",
        "limit": args.limit,
        "runs": [
            {
                **{key: value for key, value in run.items() if key != "samples"},
                "eligible": len(run["samples"]),
                "selected": len(selected[run["run_id"]]),
                "scored": 0,
                "mean": None,
                "cases": [],
            }
            for run in runs
        ],
    }
    scored = 0
    async with AsyncOpenAI(
        base_url="http://127.0.0.1:11434/v1",
        api_key="ollama",
        max_retries=0,
        timeout=90,
    ) as client:
        llm = llm_factory(
            args.model, client=client, mode=Mode.JSON_SCHEMA, temperature=0, max_tokens=768
        )
        metric = Faithfulness(llm=llm)
        for run, result in zip(runs, report["runs"]):
            for question_id in selected[run["run_id"]]:
                start = time.monotonic()
                score = None
                status = None
                try:
                    value = (await metric.ascore(**run["samples"][question_id])).value
                    if math.isfinite(value) and 0 <= value <= 1:
                        score = float(value)
                    else:
                        status = "no_valid_score"
                except (InstructorError, OpenAIError, TimeoutError, ValueError) as error:
                    status = type(error).__name__
                elapsed = round(time.monotonic() - start, 2)
                result["cases"].append(
                    {"id": question_id, "score": score, "status": status, "seconds": elapsed}
                )
                scores = [case["score"] for case in result["cases"] if case["score"] is not None]
                result["scored"] = len(scores)
                result["mean"] = mean(scores) if scores else None
                scored += score is not None
                save_report(args.output, report)
                print(run["config"], run["split"], question_id, score, status, f"{elapsed}s")
    save_report(args.output, report)
    if scored == 0:
        raise SystemExit("RAGAS yielded no valid scores. See report for sample statuses.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="append", required=True, help="B2=PATH/outputs.jsonl")
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="Matched questions per split and seed, or 0 for every eligible answer.",
    )
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Installed Ollama judge model.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    if args.limit < 0:
        parser.error("--limit must be nonnegative")
    asyncio.run(score_runs(args))


if __name__ == "__main__":
    main()
