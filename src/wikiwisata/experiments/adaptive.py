"""Pipeline B4: planner, retrieval, evidence check, answer, verifier."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict
from pathlib import Path
from typing import Any

from wikiwisata.evaluation.decision_provenance import decision_provenance
from wikiwisata.experiments.destination_guard import non_destination_subject
from wikiwisata.experiments.generate import Generation, generate
from wikiwisata.experiments.parse import parse_answer_with_normalization
from wikiwisata.experiments.prompt_manager import get_entry, read_prompt, render_few_shot
from wikiwisata.experiments.retrieval import (
    dedupe_passages,
    ensure_citations,
    format_passages,
    normalize_citations,
    normalize_evidence,
    search,
    truncate_passages,
)
from wikiwisata.experiments.stages.agent import run_tool_loop
from wikiwisata.experiments.stages.planner import plan
from wikiwisata.experiments.stages.verifier import (
    apply_verification,
    check_evidence,
    verify_claims,
    verify_claims_in_context,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
PROMPTS_DIR = REPO_ROOT / "prompts"
SCHEMA_PATH = REPO_ROOT / "schemas/answer.schema.json"


def _fill(template: str, values: dict[str, Any]) -> str:
    result = template
    for key, value in values.items():
        result = result.replace("{" + key + "}", str(value))
    return result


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
    except Exception as exc:  # noqa: BLE001 - output model bisa rusak atau gagal validasi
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
    except Exception as exc:  # noqa: BLE001 - sama seperti percobaan pertama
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


def _supported_claims(parsed: dict[str, Any] | None) -> list[dict[str, Any]]:
    if not isinstance(parsed, dict):
        return []
    return [
        claim
        for claim in parsed.get("claims", [])
        if isinstance(claim, dict) and claim.get("status") == "supported"
    ]


def enforce_claim_support(
    parsed: dict[str, Any] | None, verification: dict[str, Any] | None,
) -> str | None:
    if parsed is None or parsed.get("verdict") != "answered" or _supported_claims(parsed):
        return None
    parsed["verdict"] = "abstain"
    if verification and verification["status"] == "verification_failed":
        parsed["abstain_reason"] = "Verifikasi klaim gagal."
        return "verification_failed"
    parsed["abstain_reason"] = "Tidak ada klaim yang didukung passage."
    return "no_supported_claims"


def _needs_answer_retry(parsed: dict[str, Any] | None) -> bool:
    """Ulangi jawaban bila gagal parse, abstain, atau menjawab tanpa klaim didukung."""
    if parsed is None:
        return True
    if parsed.get("verdict") == "abstain":
        return True
    return parsed.get("verdict") == "answered" and not _supported_claims(parsed)


def _answer_attempt(
    item: dict[str, Any],
    passages: list[Any],
    passages_text: str,
    config: dict[str, Any],
    seed: int,
    config_id: str,
    prompt_id: str,
    prompt_version: str,
    repair_template: str,
    tool_calls: list[dict[str, Any]],
    tool_results_text: str,
    extra_instruction: str = "",
) -> dict[str, Any]:
    """Satu percobaan jawab: generate, parse, normalisasi, verifikasi."""
    answer_template = read_prompt(PROMPTS_DIR, prompt_id)
    examples = ""
    entry = get_entry(PROMPTS_DIR, prompt_id)
    if entry.get("few_shot"):
        examples = render_few_shot(
            PROMPTS_DIR / entry["few_shot"], prompt_id=prompt_id,
            prompt_version=prompt_version, config_id=config_id,
        )
    answer_prompt = _fill(
        answer_template,
        {
            "question": item.get("question", ""),
            "travel_date": item.get("travel_date", ""),
            "passages": passages_text,
            "tool_results": tool_results_text or "(tidak ada)",
            "examples": examples,
        },
    )
    if extra_instruction:
        answer_prompt = answer_prompt + "\n\n" + extra_instruction
    answer_generation = generate(answer_prompt, config, seed=seed)
    parsed, normalized, parse_error, repair_generation, repair_error = _parse_answer(
        answer_generation.text, config, seed, repair_template
    )
    citations_dropped: list[str] = []
    claims_downgraded = 0
    verifier_generation = None
    verifier_repair = None
    claim_verification = None
    if parsed is not None:
        parsed["meta"]["config_id"] = config_id
        parsed["meta"]["prompt_id"] = prompt_id
        parsed["meta"]["prompt_version"] = prompt_version
        parsed["tool_calls"] = tool_calls
        parsed, citations_dropped = normalize_citations(parsed, passages)
        parsed, first_downgrade = normalize_evidence(parsed, passages)
        claims_downgraded = first_downgrade
        verification = config.get("verification", {})
        if verification.get("enabled", True) and not verification.get(
            "fast_deterministic_only", False
        ):
            if verification.get("claim_prompt"):
                claim_verification, generations = verify_claims_in_context(
                    str(item.get("question", "")), parsed["claims"], passages, config, seed,
                )
                apply_verification(parsed, claim_verification)
                verifier_generation = generations[0] if generations else None
                verifier_repair = generations[1] if len(generations) > 1 else None
            else:
                parsed, verifier_generation = verify_claims(
                    str(item.get("question", "")), parsed, passages_text, config, seed
                )
                parsed, second_downgrade = normalize_evidence(parsed, passages)
                claims_downgraded += second_downgrade
        parsed = ensure_citations(parsed, passages)
    return {
        "parsed": parsed,
        "normalized": normalized,
        "parse_error": parse_error,
        "answer_generation": answer_generation,
        "repair_generation": repair_generation,
        "repair_error": repair_error,
        "verifier_generation": verifier_generation,
        "verifier_repair": verifier_repair,
        "claim_verification": claim_verification,
        "citations_dropped": citations_dropped,
        "claims_downgraded": claims_downgraded,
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
    rerank_calls_before = getattr(retriever, "reranker_calls", 0)
    question = str(item.get("question", ""))
    if config.get("planner", {}).get("enabled", True):
        sub_questions, planner_generation = plan(question, config, seed)
    else:
        sub_questions, planner_generation = [question], None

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
                force_rerank=(None if config.get("retrieval", {}).get("rerank_adaptive") else False),
            )
        )
    passages = dedupe_passages(passages)
    if config.get("budget", {}).get("truncate_context"):
        passages = truncate_passages(
            passages, int(config.get("budget", {}).get("max_context_tokens", 0))
        )
    passages_text = format_passages(passages)

    if config.get("verification", {}).get("skip_evidence_check", False):
        evidence = {
            "sufficient": bool(passages),
            "missing": [],
            "reason": "fast_serving",
        }
        evidence_generation = None
        evidence_generations = []
    else:
        evidence, evidence_generation = check_evidence(
            question, passages_text, config, seed
        )
        evidence_generations = [evidence_generation]
    retry_count = 0
    max_retries = int(config.get("verification", {}).get("max_retries", 1))

    if not evidence.get("sufficient") and max_retries > 0:
        retry_count = 1
        more = search(retriever, config, item, force_rerank=(None if config.get("retrieval", {}).get("rerank_adaptive") else False))
        passages = dedupe_passages(passages + more)
        if config.get("budget", {}).get("truncate_context"):
            passages = truncate_passages(
                passages, int(config.get("budget", {}).get("max_context_tokens", 0))
            )
        passages_text = format_passages(passages)
        evidence, evidence_generation = check_evidence(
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
    verifier_repair = None
    claim_verification = None
    tool_calls: list[dict[str, Any]] = []
    tool_plan_trace: list[dict[str, Any]] = []
    tool_results_text = ""
    tool_generations: list[Generation] = []
    citations_dropped: list[str] = []
    claims_downgraded = 0
    answer_retry = False
    answer_attempts = []
    answer_retry_attempted = False
    forced_abstain = False
    abstain_cause = None
    verification_enabled = bool(
        config.get("verification", {}).get("enabled", True)
    )

    evidence_sufficient = bool(evidence.get("sufficient"))
    guard_subject = None
    if config.get("abstain", {}).get("destination_guard", False):
        guard_subject = non_destination_subject(
            question, REPO_ROOT / "data/articles.jsonl"
        )

    if guard_subject:
        parsed = _forced_abstain(
            item,
            config_id,
            prompt_id,
            prompt_version,
            f"Subjek pertanyaan '{guard_subject}' bukan destinasi.",
        )
        forced_abstain = True
        abstain_cause = "non_destination"
    elif not passages:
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
                trace=tool_plan_trace,
            )
        attempt = _answer_attempt(
            item,
            passages,
            passages_text,
            config,
            seed,
            config_id,
            prompt_id,
            prompt_version,
            repair_template,
            tool_calls,
            tool_results_text,
        )
        answer_attempts.append(deepcopy(attempt))
        answer_retry_enabled = bool(
            config.get("verification", {}).get("answer_retry", False)
        )
        if answer_retry_enabled and _needs_answer_retry(attempt["parsed"]):
            answer_retry_attempted = True
            nudge = (
                "Passage di atas kemungkinan memuat jawaban. Jangan abstain bila "
                "ada passage relevan. Tulis klaim yang didukung passage dan isi "
                "evidence_ids dengan nomor passage. Bagian yang benar-benar tidak "
                "ada boleh berstatus unknown, tetapi jawab bagian yang ada."
            )
            retry_attempt = _answer_attempt(
                item,
                passages,
                passages_text,
                config,
                seed,
                config_id,
                prompt_id,
                prompt_version,
                repair_template,
                tool_calls,
                tool_results_text,
                extra_instruction=nudge,
            )
            answer_attempts.append(deepcopy(retry_attempt))
            if len(_supported_claims(retry_attempt["parsed"])) > len(
                _supported_claims(attempt["parsed"])
            ):
                attempt = retry_attempt
                answer_retry = True

        parsed = attempt["parsed"]
        normalized = attempt["normalized"]
        parse_error = attempt["parse_error"]
        answer_generation = attempt["answer_generation"]
        repair_generation = attempt["repair_generation"]
        repair_error = attempt["repair_error"]
        verifier_generation = attempt["verifier_generation"]
        verifier_repair = attempt["verifier_repair"]
        claim_verification = attempt["claim_verification"]
        citations_dropped = attempt["citations_dropped"]
        claims_downgraded = attempt["claims_downgraded"]

        abstain_cause = enforce_claim_support(parsed, claim_verification)

    generations = [*evidence_generations, *tool_generations]
    if planner_generation is not None:
        generations.insert(0, planner_generation)
    if answer_generation is not None:
        generations.append(answer_generation)
    if verifier_generation is not None:
        generations.append(verifier_generation)
    if verifier_repair is not None:
        generations.append(verifier_repair)
    if repair_generation is not None:
        generations.append(repair_generation)

    result = {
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
        "answer_retry": answer_retry,
        "answer_retry_attempted": answer_retry_attempted,
        "answer_attempts": [
            {"selected": index == (1 if answer_retry else 0),
             "answer": asdict(entry["answer_generation"]),
             "repair": asdict(entry["repair_generation"]) if entry["repair_generation"] else None,
             "verifier": asdict(entry["verifier_generation"]) if entry["verifier_generation"] else None,
             "verifier_repair": asdict(entry["verifier_repair"]) if entry["verifier_repair"] else None,
             "claim_verification": entry["claim_verification"],
             "normalized": entry["normalized"], "parse_error": entry["parse_error"],
             "parsed": entry["parsed"]}
            for index, entry in enumerate(answer_attempts)
        ],
        "tool_calls": tool_calls,
        "tool_plan_trace": tool_plan_trace,
        "sub_questions": sub_questions,
        "planner_raw": planner_generation.text if planner_generation else None,
        "evidence_raw": evidence_generation.text if evidence_generation else "",
        "verifier_raw": verifier_generation.text if verifier_generation else None,
        "claim_verification": claim_verification,
        "evidence": evidence,
        "evidence_sufficient": evidence_sufficient,
        "verification_enabled": verification_enabled,
        "rerank_requested": bool(config.get("retrieval", {}).get("rerank_adaptive")
                                 and config.get("retrieval", {}).get("backend") == "hybrid_rerank"),
        "rerank_used": getattr(retriever, "reranker_calls", 0) > rerank_calls_before,
        "rerank_calls": getattr(retriever, "reranker_calls", 0) - rerank_calls_before,
        "prompt_tokens": sum(item.prompt_tokens for item in generations),
        "output_tokens": sum(item.output_tokens for item in generations),
        "latency_ms": round(sum(item.latency_ms for item in generations), 1),
        "seed": seed,
    }

    result["decision_provenance"] = decision_provenance(result)
    all_generations = [*evidence_generations, *tool_generations]
    if planner_generation is not None:
        all_generations.append(planner_generation)
    for entry in answer_attempts:
        all_generations.extend(entry[key] for key in
                               ("answer_generation", "repair_generation",
                                "verifier_generation", "verifier_repair")
                               if entry[key] is not None)
    result["generation_totals_all_attempts"] = {
        "prompt_tokens": sum(g.prompt_tokens for g in all_generations),
        "output_tokens": sum(g.output_tokens for g in all_generations),
        "generation_latency_ms": sum(g.latency_ms for g in all_generations),
        "scope": "all recorded generations including discarded retry; excludes retrieval/wall overhead",
    }
    return result
