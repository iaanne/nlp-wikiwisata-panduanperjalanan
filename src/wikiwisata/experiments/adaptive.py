"""Pipeline B4: planner, retrieval, evidence check, answer, verifier."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from wikiwisata.experiments.generate import Generation, generate
from wikiwisata.experiments.parse import (
    extract_json,
    parse_answer_with_normalization,
)
from wikiwisata.experiments.prompt_manager import read_prompt
from wikiwisata.experiments.retrieval import (
    dedupe_passages,
    ensure_citations,
    format_passages,
    normalize_citations,
    normalize_evidence,
    search,
)
from wikiwisata.experiments.stages.agent import run_tool_loop

REPO_ROOT = Path(__file__).resolve().parents[3]
PROMPTS_DIR = REPO_ROOT / "prompts"
SCHEMA_PATH = REPO_ROOT / "schemas/answer.schema.json"

STATUS_ALIASES = {
    "unsupported": "unknown",
    "not_supported": "unknown",
    "refuted": "contradicted",
}


def _fill(template: str, values: dict[str, Any]) -> str:
    result = template
    for key, value in values.items():
        result = result.replace("{" + key + "}", str(value))
    return result


def _json(text: str) -> dict[str, Any] | None:
    try:
        data = extract_json(text)
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def _plan(
    question: str,
    config: dict[str, Any],
    seed: int,
) -> tuple[list[str], Generation]:
    prompt = read_prompt(PROMPTS_DIR, "query_planner")
    prompt = prompt + f"\n\nPertanyaan: {question}"
    generation = generate(prompt, config, seed=seed)
    data = _json(generation.text)
    if not data or not isinstance(data.get("sub_questions"), list):
        return [question], generation

    sub_questions = []
    for item in data["sub_questions"]:
        if not isinstance(item, dict):
            continue
        text = str(item.get("text", "")).strip()
        needs_retrieval = item.get("needs_retrieval", True)
        if text and needs_retrieval:
            sub_questions.append(text)
    return sub_questions or [question], generation


def _check_evidence(
    question: str,
    passages_text: str,
    config: dict[str, Any],
    seed: int,
) -> tuple[dict[str, Any], Generation]:
    prompt = read_prompt(PROMPTS_DIR, "evidence_check")
    prompt = (
        prompt
        + f"\n\nPertanyaan: {question}\n\nPassage:\n{passages_text}"
    )
    generation = generate(prompt, config, seed=seed)
    data = _json(generation.text)
    if not isinstance(data, dict) or "sufficient" not in data:
        return {
            "sufficient": passages_text != "(tidak ada passage)",
            "missing": [],
            "reason": "",
        }, generation

    sufficient = data.get("sufficient")
    if isinstance(sufficient, str):
        sufficient = sufficient.strip().lower() in {"true", "yes", "ya", "cukup"}
    data["sufficient"] = bool(sufficient)
    return data, generation


def _verify_claims(
    question: str,
    parsed: dict[str, Any],
    passages_text: str,
    config: dict[str, Any],
    seed: int,
) -> tuple[dict[str, Any], Generation]:
    claims = parsed.get("claims", [])
    prompt = read_prompt(PROMPTS_DIR, "claim_verifier")
    prompt = (
        prompt
        + f"\n\nPertanyaan: {question}"
        + f"\n\nKlaim:\n{json.dumps(claims, ensure_ascii=False)}"
        + f"\n\nPassage:\n{passages_text}"
    )
    generation = generate(prompt, config, seed=seed)
    data = _json(generation.text)

    if isinstance(data, dict) and isinstance(data.get("claims"), list):
        by_id = {
            str(item.get("claim_id")): item
            for item in data["claims"]
            if isinstance(item, dict)
        }
        for claim in claims:
            update = by_id.get(str(claim.get("claim_id")))
            if not update:
                continue
            status = str(update.get("status", "")).strip().lower()
            status = STATUS_ALIASES.get(status, status)
            new_evidence = update.get("evidence_ids")
            has_evidence = isinstance(new_evidence, list) and bool(new_evidence)
            if status == "contradicted" and not has_evidence:
                # Kontradiksi adalah tuduhan yang butuh bukti dari verifier.
                continue
            if has_evidence:
                claim["evidence_ids"] = new_evidence
            if status in {"supported", "unknown", "contradicted"}:
                claim["status"] = status

    parsed["claims"] = claims
    return parsed, generation


def _parse_answer(
    raw: str,
    config: dict[str, Any],
    seed: int,
    repair_template: str,
) -> tuple[
    dict[str, Any] | None,
    list[str],
    str | None,
    Generation | None,
    str | None,
]:
    try:
        parsed, normalized = parse_answer_with_normalization(raw, SCHEMA_PATH)
        return parsed, normalized, None, None, None
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"

    repair_prompt = _fill(
        repair_template,
        {"error": error, "raw_output": raw},
    )
    repaired = generate(repair_prompt, config, seed=seed)
    try:
        parsed, normalized = parse_answer_with_normalization(
            repaired.text, SCHEMA_PATH
        )
        return parsed, normalized, None, repaired, error
    except Exception as exc:
        return (
            None,
            [],
            f"{error} | repair: {type(exc).__name__}: {exc}",
            repaired,
            error,
        )


def _forced_abstain(
    item: dict[str, Any],
    config_id: str,
    prompt_id: str,
    prompt_version: str,
    reason: str,
) -> dict[str, Any]:
    return {
        "answer": "",
        "claims": [],
        "citations": [],
        "verdict": "abstain",
        "abstain_reason": reason,
        "tool_calls": [],
        "meta": {
            "config_id": config_id,
            "prompt_id": prompt_id,
            "prompt_version": prompt_version,
        },
    }


def run_item(
    item: dict[str, Any],
    config: dict[str, Any],
    retriever: Any,
    seed: int,
    config_id: str,
    prompt_id: str,
    prompt_version: str,
    repair_template: str,
) -> dict[str, Any]:
    question = str(item.get("question", ""))
    sub_questions, planner_generation = _plan(question, config, seed)

    passages = []
    queries = list(dict.fromkeys([question, *sub_questions]))
    for query in queries:
        passages.extend(
            search(
                retriever,
                config,
                {
                    "question": query,
                    "city": item.get("city"),
                    "category": item.get("category"),
                },
                force_rerank=False,
            )
        )
    passages = dedupe_passages(passages)
    passages_text = format_passages(passages)

    evidence, evidence_generation = _check_evidence(
        question, passages_text, config, seed
    )
    evidence_generations = [evidence_generation]
    retry_count = 0
    max_retries = int(config.get("verification", {}).get("max_retries", 1))

    if not evidence.get("sufficient") and max_retries > 0:
        retry_count = 1
        more = search(retriever, config, item, force_rerank=False)
        passages = dedupe_passages(passages + more)
        passages_text = format_passages(passages)
        evidence, evidence_generation = _check_evidence(
            question, passages_text, config, seed
        )
        evidence_generations.append(evidence_generation)

    parsed = None
    parse_error = None
    normalized: list[str] = []
    answer_generation = None
    repair_generation = None
    repair_error = None
    verifier_generation = None
    tool_calls: list[dict[str, Any]] = []
    tool_results_text = ""
    tool_generations: list[Generation] = []
    citations_dropped: list[str] = []
    claims_downgraded = 0
    forced_abstain = False
    abstain_cause = None
    verification_enabled = bool(
        config.get("verification", {}).get("enabled", True)
    )

    evidence_sufficient = bool(evidence.get("sufficient"))
    if not passages:
        parsed = _forced_abstain(
            item,
            config_id,
            prompt_id,
            prompt_version,
            "Tidak ada passage yang ditemukan.",
        )
        forced_abstain = True
        abstain_cause = "no_passages"
    else:
        if config.get("tools", {}).get("enabled"):
            tool_calls, tool_results_text, tool_generations = run_tool_loop(
                question,
                str(item.get("travel_date", "")),
                passages_text,
                config,
                seed,
            )
        answer_template = read_prompt(PROMPTS_DIR, prompt_id)
        answer_prompt = _fill(
            answer_template,
            {
                "question": question,
                "travel_date": item.get("travel_date", ""),
                "passages": passages_text,
                "tool_results": tool_results_text or "(tidak ada)",
            },
        )
        answer_generation = generate(answer_prompt, config, seed=seed)
        (
            parsed,
            normalized,
            parse_error,
            repair_generation,
            repair_error,
        ) = _parse_answer(
            answer_generation.text, config, seed, repair_template
        )

        if parsed is not None:
            parsed["meta"]["config_id"] = config_id
            parsed["meta"]["prompt_id"] = prompt_id
            parsed["meta"]["prompt_version"] = prompt_version
            parsed["tool_calls"] = tool_calls
            parsed, citations_dropped = normalize_citations(parsed, passages)
            parsed, first_downgrade = normalize_evidence(parsed, passages)
            if verification_enabled:
                parsed, verifier_generation = _verify_claims(
                    question, parsed, passages_text, config, seed
                )
                parsed, second_downgrade = normalize_evidence(parsed, passages)
                claims_downgraded = first_downgrade + second_downgrade
            else:
                claims_downgraded = first_downgrade
            parsed = ensure_citations(parsed, passages)

            supported = [
                claim
                for claim in parsed.get("claims", [])
                if claim.get("status") == "supported"
            ]
            if parsed.get("verdict") == "answered" and not supported:
                parsed["verdict"] = "abstain"
                parsed["abstain_reason"] = (
                    "Tidak ada klaim yang didukung passage."
                )
                abstain_cause = "no_supported_claims"

    generations = [planner_generation, *evidence_generations, *tool_generations]
    if answer_generation is not None:
        generations.append(answer_generation)
    if verifier_generation is not None:
        generations.append(verifier_generation)
    if repair_generation is not None:
        generations.append(repair_generation)

    return {
        "id": item.get("id"),
        "slice": item.get("slice"),
        "answerable": item.get("answerable"),
        "question": item.get("question"),
        "travel_date": item.get("travel_date"),
        "config_id": config_id,
        "prompt_id": prompt_id,
        "prompt_version": prompt_version,
        "raw_output": answer_generation.text if answer_generation else "",
        "output": parsed,
        "parse_error": parse_error,
        "normalized": normalized,
        "format_repair": repair_generation is not None,
        "repair_raw_output": (
            repair_generation.text if repair_generation is not None else None
        ),
        "repair_error": repair_error,
        "repair_prompt_tokens": (
            repair_generation.prompt_tokens if repair_generation else 0
        ),
        "repair_output_tokens": (
            repair_generation.output_tokens if repair_generation else 0
        ),
        "repair_latency_ms": (
            repair_generation.latency_ms if repair_generation else 0.0
        ),
        "retrieved_passage_ids": [
            str(passage["passage_id"]) for passage in passages
        ],
        "citations_dropped": citations_dropped,
        "claims_downgraded": claims_downgraded,
        "forced_abstain": forced_abstain,
        "abstain_cause": abstain_cause,
        "retry_count": retry_count,
        "tool_calls": tool_calls,
        "sub_questions": sub_questions,
        "planner_raw": planner_generation.text,
        "evidence_raw": evidence_generation.text,
        "verifier_raw": verifier_generation.text if verifier_generation else None,
        "evidence": evidence,
        "evidence_sufficient": evidence_sufficient,
        "verification_enabled": verification_enabled,
        "rerank_used": False,
        "prompt_tokens": sum(item.prompt_tokens for item in generations),
        "output_tokens": sum(item.output_tokens for item in generations),
        "latency_ms": round(sum(item.latency_ms for item in generations), 1),
        "seed": seed,
    }
