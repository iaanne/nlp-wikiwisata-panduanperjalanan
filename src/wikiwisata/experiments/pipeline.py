"""Pipeline tunggal untuk B0 sampai B6.

Stage dimatikan lewat config, bukan lewat file pipeline terpisah.
"""

from __future__ import annotations

import gc
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import torch

from wikiwisata.evaluation.decision_provenance import decision_provenance
from wikiwisata.experiments.config import SPLIT_FILES, load_config
from wikiwisata.experiments.generate import generate
from wikiwisata.experiments.parse import parse_answer_with_normalization, raw_schema_valid
from wikiwisata.experiments.prompt_manager import (
    get_entry,
    read_prompt,
    render_few_shot,
)
from wikiwisata.experiments.retrieval import (
    ensure_citations,
    format_passages,
    load_retriever,
    normalize_citations,
    normalize_evidence,
    reranker_from_config,
    search,
    truncate_passages,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
PROMPTS_DIR = REPO_ROOT / "prompts"
SCHEMA_PATH = REPO_ROOT / "schemas/answer.schema.json"
BENCHMARK_DIR = REPO_ROOT / "data/benchmark"


def fill_template(template: str, values: dict[str, Any]) -> str:
    """Ganti placeholder tanpa menyentuh kurung kurawal JSON."""
    result = template
    for key, value in values.items():
        result = result.replace("{" + key + "}", str(value))
    return result


def load_split(split: str) -> list[dict[str, Any]]:
    filename = SPLIT_FILES.get(split)
    if filename is None:
        raise ValueError(f"Split tidak dikenal: {split}")

    path = BENCHMARK_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Dataset split tidak ada: {path}")

    items: list[dict[str, Any]] = []
    for line_number, line in enumerate(
        path.read_text(encoding="utf-8").splitlines(), 1
    ):
        if not line.strip():
            continue
        try:
            items.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_number}: JSONL rusak: {exc}") from exc

    if not items:
        raise ValueError(f"Dataset split kosong: {path}")
    return items


def _p95(values: list[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, round(0.95 * (len(ordered) - 1)))
    return ordered[index]


def summarize(
    results: list[dict[str, Any]],
    config_id: str,
    split: str,
    seed: int,
) -> dict[str, Any]:
    total = len(results)
    parsed = [result for result in results if result["parse_error"] is None]
    strict = [result for result in parsed if not result.get("normalized")]
    abstain = [
        result
        for result in results
        if (result["output"] or {}).get("verdict") == "abstain"
    ]
    answered = [
        result
        for result in results
        if (result["output"] or {}).get("verdict") == "answered"
    ]
    answerable = [result for result in results if result["answerable"] is True]
    unanswerable = [result for result in results if result["answerable"] is False]
    supported_without_evidence = sum(
        1
        for result in results
        if result["output"]
        for claim in result["output"].get("claims", [])
        if claim.get("status") == "supported" and not claim.get("evidence_ids")
    )

    return {
        "config_id": config_id,
        "split": split,
        "seed": seed,
        "items": total,
        "parsed": len(parsed),
        "parse_failures": total - len(parsed),
        "parse_rate": round(len(parsed) / total, 4) if total else 0.0,
        "strict_parsed": len(strict),
        "strict_parse_rate": round(len(strict) / total, 4) if total else 0.0,
        "normalized_items": len(parsed) - len(strict),
        "raw_answer_schema_valid": sum(
            raw_schema_valid(row.get("raw_output"), SCHEMA_PATH) for row in results
        ),
        "raw_answer_present": sum(isinstance(row.get("raw_output"), str) for row in results),
        "raw_repair_schema_valid": sum(
            raw_schema_valid(row.get("repair_raw_output"), SCHEMA_PATH) for row in results
        ),
        "raw_repair_present": sum(
            isinstance(row.get("repair_raw_output"), str) for row in results
        ),
        "answered": len(answered),
        "abstain": len(abstain),
        "abstain_on_answerable": sum(
            1
            for result in answerable
            if (result["output"] or {}).get("verdict") == "abstain"
        ),
        "abstain_on_unanswerable": sum(
            1
            for result in unanswerable
            if (result["output"] or {}).get("verdict") == "abstain"
        ),
        "supported_without_evidence": supported_without_evidence,
        "retrieval_items": sum(
            1 for result in results if result.get("retrieved_passage_ids")
        ),
        "mean_passages": (
            round(
                sum(
                    len(result.get("retrieved_passage_ids", []))
                    for result in results
                )
                / total,
                2,
            )
            if total
            else 0.0
        ),
        "citations_dropped": sum(
            len(result.get("citations_dropped", [])) for result in results
        ),
        "claims_downgraded": sum(
            result.get("claims_downgraded", 0) for result in results
        ),
        "forced_abstain": sum(
            1 for result in results if result.get("forced_abstain")
        ),
        "abstain_no_passages": sum(
            1 for result in results if result.get("abstain_cause") == "no_passages"
        ),
        "abstain_insufficient_evidence": sum(
            1
            for result in results
            if result.get("abstain_cause") == "insufficient_evidence"
        ),
        "abstain_no_supported_claims": sum(
            1
            for result in results
            if result.get("abstain_cause") == "no_supported_claims"
        ),
        "evidence_insufficient_items": sum(
            1
            for result in results
            if result.get("evidence_sufficient") is False
        ),
        "retry_items": sum(
            1 for result in results if result.get("retry_count", 0) > 0
        ),
        "format_repairs": sum(
            1 for result in results if result.get("format_repair")
        ),
        "repair_successes": sum(
            1
            for result in results
            if result.get("format_repair") and result["parse_error"] is None
        ),
        "total_repair_prompt_tokens": sum(
            result.get("repair_prompt_tokens", 0) for result in results
        ),
        "total_repair_output_tokens": sum(
            result.get("repair_output_tokens", 0) for result in results
        ),
        "total_prompt_tokens": sum(result["prompt_tokens"] for result in results),
        "total_output_tokens": sum(result["output_tokens"] for result in results),
        "mean_latency_ms": (
            round(sum(result["latency_ms"] for result in results) / total, 1)
            if total
            else 0.0
        ),
        "p95_latency_ms": _p95([result["latency_ms"] for result in results]),
    }


def _retriever_for_config(config: dict[str, Any]):
    retrieval = config.get("retrieval", {})
    if not retrieval.get("enabled"):
        return None
    return load_retriever(
        str(retrieval.get("chunking", "fixed")),
        reranker_model=(
            (retrieval.get("reranker_model") or reranker_from_config())
            if retrieval.get("backend") == "hybrid_rerank"
            else None
        ),
        reranker_device=retrieval.get("reranker_device"),
        reranker_batch_size=retrieval.get("reranker_batch_size"),
        reranker_offload=bool(retrieval.get("reranker_offload")),
        dense_store=retrieval.get("dense_store", "numpy"),
    )


def run(
    config: dict[str, Any],
    split: str = "dev",
    seed: int | None = None,
) -> dict[str, Any]:
    items = load_split(split)
    seed_value = int(seed if seed is not None else config.get("seed", 13))
    retriever = _retriever_for_config(config)
    return run_items(
        config,
        items,
        seed_value,
        retriever=retriever,
        free_retriever=True,
        split=split,
    )


def run_items(
    config: dict[str, Any],
    items: list[dict[str, Any]],
    seed: int,
    retriever: Any = None,
    free_retriever: bool = True,
    split: str = "predict",
    on_item: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    prompt_id = str(config["prompt"])
    template = read_prompt(PROMPTS_DIR, prompt_id)
    entry = get_entry(PROMPTS_DIR, prompt_id)
    repair_template = read_prompt(
        PROMPTS_DIR, config.get("format_repair_prompt", "format_repair"),
    )
    config_id = str(config.get("id", "UNKNOWN"))
    seed_value = int(seed)
    examples_text = ""
    if entry.get("few_shot"):
        examples_text = render_few_shot(
            PROMPTS_DIR / entry["few_shot"],
            prompt_id=prompt_id,
            prompt_version=entry["version"],
            config_id=config_id,
        )

    adaptive_pipeline = bool(config.get("planner", {}).get("enabled")) or bool(
        config.get("verification", {}).get("enabled")
    )
    if adaptive_pipeline:
        if retriever is None:
            raise ValueError("Konfigurasi adaptive membutuhkan retrieval")
        from wikiwisata.experiments.adaptive import run_item as run_adaptive_item

        results = []
        for item in items:
            result = run_adaptive_item(
                item,
                config,
                retriever,
                seed_value,
                config_id,
                prompt_id,
                entry["version"],
                repair_template,
            )
            results.append(result)
            if on_item is not None:
                on_item(result)
        return {
            "items": results,
            "summary": summarize(results, config_id, split, seed_value),
        }

    results: list[dict[str, Any]] = []
    if retriever is not None:
        retrieved = []
        retrieval_traces = []
        for item in items:
            calls_before = getattr(retriever, "reranker_calls", 0)
            retrieved.append(search(retriever, config, item))
            retrieval_traces.append({
                "backend": config.get("retrieval", {}).get("backend"),
                "rerank_calls": getattr(retriever, "reranker_calls", 0) - calls_before,
            })
        if config.get("budget", {}).get("truncate_context"):
            budget_tokens = int(config.get("budget", {}).get("max_context_tokens", 0))
            retrieved = [
                truncate_passages(passages, budget_tokens) for passages in retrieved
            ]
        if free_retriever:
            retriever._reranker = None
            retriever._encoder = None
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
    else:
        retrieved = [[] for _ in items]
        retrieval_traces = [{"backend": None, "rerank_calls": 0} for _ in items]

    for item, passages, retrieval_trace in zip(items, retrieved, retrieval_traces):
        passages_text = format_passages(passages)
        prompt = fill_template(
            template,
            {
                "question": item.get("question", ""),
                "travel_date": item.get("travel_date", ""),
                "passages": passages_text,
                "examples": examples_text,
            },
        )
        generation = generate(prompt, config, seed=seed_value)

        parsed = None
        parse_error = None
        normalized: list[str] = []
        format_repair = False
        repair_raw_output = None
        repair_prompt_tokens = 0
        repair_output_tokens = 0
        repair_latency_ms = 0.0
        repair_termination = None

        try:
            parsed, normalized = parse_answer_with_normalization(
                generation.text, SCHEMA_PATH
            )
            parsed["meta"]["config_id"] = config_id
            parsed["meta"]["prompt_id"] = prompt_id
            parsed["meta"]["prompt_version"] = entry["version"]
        except Exception as exc:  # noqa: BLE001 - capture malformed model output
            parse_error = f"{type(exc).__name__}: {exc}"

        if parse_error is not None:
            format_repair = True
            repair_prompt = fill_template(
                repair_template,
                {"error": parse_error, "raw_output": generation.text},
            )
            repaired = generate(repair_prompt, config, seed=seed_value)
            repair_raw_output = repaired.text
            repair_prompt_tokens = repaired.prompt_tokens
            repair_output_tokens = repaired.output_tokens
            repair_latency_ms = repaired.latency_ms
            repair_termination = repaired.termination
            try:
                parsed, normalized = parse_answer_with_normalization(
                    repaired.text, SCHEMA_PATH
                )
                parsed["meta"]["config_id"] = config_id
                parsed["meta"]["prompt_id"] = prompt_id
                parsed["meta"]["prompt_version"] = entry["version"]
                parse_error = None
            except Exception as exc:  # noqa: BLE001 - capture malformed model output
                parse_error = (
                    f"{parse_error} | repair: {type(exc).__name__}: {exc}"
                )

        citations_dropped: list[str] = []
        claims_downgraded = 0
        forced_abstain = False
        if parsed is not None and passages:
            parsed, citations_dropped = normalize_citations(parsed, passages)
            parsed, claims_downgraded = normalize_evidence(parsed, passages)
            parsed = ensure_citations(parsed, passages)
        elif parsed is not None and retriever is not None and not passages:
            parsed = {
                "answer": "",
                "claims": [],
                "citations": [],
                "verdict": "abstain",
                "abstain_reason": "Tidak ada passage yang ditemukan.",
                "tool_calls": [],
                "meta": {
                    "config_id": config_id,
                    "prompt_id": prompt_id,
                    "prompt_version": entry["version"],
                },
            }
            forced_abstain = True
        elif (
            parsed is not None
            and retriever is None
            and config.get("abstain", {}).get("enabled")
        ):
            parsed, claims_downgraded = normalize_evidence(parsed, [])
            if parsed.get("citations"):
                parsed["citations"] = []
                normalized.append("citations:cleared")

        results.append(
            {
                "id": item.get("id"),
                "slice": item.get("slice"),
                "answerable": item.get("answerable"),
                "question": item.get("question"),
                "travel_date": item.get("travel_date"),
                "config_id": config_id,
                "prompt_id": prompt_id,
                "prompt_version": entry["version"],
                "raw_output": generation.text,
                "answer_termination": generation.termination,
                "repair_termination": repair_termination,
                "output": parsed,
                "parse_error": parse_error,
                "normalized": normalized,
                "format_repair": format_repair,
                "repair_raw_output": repair_raw_output,
                "repair_prompt_tokens": repair_prompt_tokens,
                "repair_output_tokens": repair_output_tokens,
                "repair_latency_ms": repair_latency_ms,
                "retrieved_passage_ids": [
                    str(passage["passage_id"]) for passage in passages
                ],
                "retrieval_trace": retrieval_trace,
                "citations_dropped": citations_dropped,
                "claims_downgraded": claims_downgraded,
                "forced_abstain": forced_abstain,
                "prompt_tokens": generation.prompt_tokens,
                "output_tokens": generation.output_tokens,
                "latency_ms": generation.latency_ms,
                "seed": seed_value,
            }
        )

        result = results[-1]
        result["decision_provenance"] = decision_provenance(result)
        if on_item is not None:
            on_item(result)
    return {
        "items": results,
        "summary": summarize(results, config_id, split, seed_value),
    }


def predict(
    question: str,
    travel_date: str = "",
    config_path: str | Path = "configs/experiments/b4_planner_verifier.yaml",
    seed: int = 13,
) -> dict[str, Any]:
    """Jalankan satu pertanyaan untuk API atau uji manual."""
    path = Path(config_path)
    if not path.is_absolute():
        path = REPO_ROOT / path
    config = load_config(path)
    retriever = _retriever_for_config(config)
    item = {
        "id": "predict",
        "slice": "ad_hoc",
        "answerable": None,
        "question": question,
        "travel_date": travel_date,
    }
    result = run_items(
        config,
        [item],
        seed,
        retriever=retriever,
        free_retriever=False,
        split="predict",
    )
    return result["items"][0]
