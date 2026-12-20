"""Tahap verifikasi untuk B4: cek kecukupan bukti dan verifikasi klaim.

Implementasi dipindahkan dari ``adaptive.py`` supaya bisa diuji terpisah dari
pipeline penuh.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from wikiwisata.experiments.generate import Generation, generate
from wikiwisata.experiments.parse import extract_json
from wikiwisata.experiments.prompt_manager import read_prompt
from wikiwisata.experiments.retrieval import format_passages

REPO_ROOT = Path(__file__).resolve().parents[4]
PROMPTS_DIR = REPO_ROOT / "prompts"

STATUS_ALIASES = {
    "unsupported": "unknown",
    "not_supported": "unknown",
    "refuted": "contradicted",
}


def _json(text: str) -> dict[str, Any] | None:
    try:
        data = extract_json(text)
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def check_evidence(
    question: str,
    passages_text: str,
    config: dict[str, Any],
    seed: int = 13,
) -> tuple[dict[str, Any], Generation]:
    """Tanyakan ke model apakah passage cukup untuk menjawab pertanyaan."""
    prompt = read_prompt(PROMPTS_DIR, "evidence_check")
    prompt = prompt + f"\n\nPertanyaan: {question}\n\nPassage:\n{passages_text}"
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


def verify_claims(
    question: str,
    parsed: dict[str, Any],
    passages_text: str,
    config: dict[str, Any],
    seed: int = 13,
) -> tuple[dict[str, Any], Generation]:
    """Minta model memeriksa status setiap klaim terhadap passage."""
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


def _unique_fields(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate_json_key")
        result[key] = value
    return result


def parse_verifier_output(
    generation: Generation, claim_ids: set[str], passage_ids: set[str],
) -> tuple[list[dict[str, Any]], str]:
    """Read one complete JSON response, optionally enclosed by one JSON fence."""
    termination = generation.termination or {}
    if termination.get("ended_with_eos") is not True:
        raise ValueError("length_limit" if termination.get("at_token_cap") else "eos_unconfirmed")

    text = generation.text.strip()
    opening, _, remainder = text.partition("\n")
    fenced = opening in {"```json", "```"}
    if fenced:
        body, _, closing = remainder.rpartition("\n")
        if closing != "```":
            raise ValueError("invalid_json_fence")
        text = body
    try:
        data = json.loads(text, object_pairs_hook=_unique_fields)
    except json.JSONDecodeError as exc:
        raise ValueError("invalid_or_ambiguous_json") from exc

    if not isinstance(data, dict) or data.keys() != {"claims"} or not isinstance(data["claims"], list):
        raise ValueError("invalid_verifier_schema")
    seen: set[str] = set()
    for result in data["claims"]:
        if not isinstance(result, dict) or result.keys() != {"claim_id", "status", "evidence_ids"}:
            raise ValueError("invalid_verifier_schema")
        claim_id, status, evidence_ids = result["claim_id"], result["status"], result["evidence_ids"]
        if not isinstance(claim_id, str) or claim_id not in claim_ids or claim_id in seen:
            raise ValueError("invalid_claim_identity")
        if status not in ("supported", "partially_supported", "unsupported"):
            raise ValueError("invalid_support_status")
        if (
            not isinstance(evidence_ids, list)
            or any(not isinstance(value, str) or value not in passage_ids for value in evidence_ids)
            or len(evidence_ids) != len(set(evidence_ids))
            or bool(evidence_ids) != (status != "unsupported")
        ):
            raise ValueError("invalid_verifier_evidence")
        seen.add(claim_id)
    if seen != claim_ids:
        raise ValueError("missing_claim")
    return data["claims"], "fenced_json" if fenced else "raw_json"


def verify_claims_strict(
    question: str,
    claims: list[dict[str, Any]],
    passages_text: str,
    passage_ids: set[str],
    config: dict[str, Any],
    seed: int,
    *,
    evidence_aliases: dict[str, str] | None = None,
) -> tuple[dict[str, Any], list[Generation]]:
    """Verify the same claim IDs from scratch, with at most one format repair."""
    settings = config["verification"]
    prompt_id = settings["claim_prompt"]
    before = [
        {key: claim[key] for key in ("claim_id", "status", "evidence_ids")}
        for claim in claims
    ]
    report: dict[str, Any] = {
        "status": "skipped", "before": before, "results": [], "attempts": [],
    }
    if evidence_aliases is not None:
        if evidence_aliases.keys() != passage_ids or len(set(evidence_aliases.values())) != len(passage_ids):
            raise ValueError("invalid_evidence_alias_mapping")
        report["evidence_aliases"] = evidence_aliases
    generations: list[Generation] = []
    if not claims:
        return report, generations

    claim_ids = {claim["claim_id"] for claim in claims}
    error = None
    if len(claim_ids) != len(claims) or not all(value.strip() for value in claim_ids):
        error = "invalid_input_claim_identity"
    else:
        identity = [{key: claim[key] for key in ("claim_id", "text")} for claim in claims]
        prompt = (
            read_prompt(PROMPTS_DIR, prompt_id)
            + f"\n\nPertanyaan: {question}"
            + f"\n\nKlaim:\n{json.dumps(identity, ensure_ascii=False)}"
            + f"\n\nPassage:\n{passages_text}"
        )
        max_repair = settings.get("claim_max_repair", 0)
        if type(max_repair) is not int or max_repair not in (0, 1):
            raise ValueError("claim_max_repair must be 0 or 1")
        for attempt in range(1 + max_repair):
            # Re-read evidence and regenerate. Never echo an ambiguous or truncated result.
            retry = (f"\n\nPercobaan sebelumnya ditolak ({error}). "
                     "Periksa jumlah ID klaim dan keluarkan satu objek JSON ringkas."
                     if attempt else "")
            generation = generate(prompt + retry, config, seed=seed)
            generations.append(generation)
            try:
                updates, encoding = parse_verifier_output(generation, claim_ids, passage_ids)
            except ValueError as exc:
                error = str(exc)
                report["attempts"].append({"status": "verification_failed", "reason": error})
            else:
                if evidence_aliases is not None:
                    report["accepted_alias_results"] = updates
                    updates = [
                        {**update, "evidence_ids": [evidence_aliases[key] for key in update["evidence_ids"]]}
                        for update in updates
                    ]
                report["attempts"].append({"status": "valid", "encoding": encoding})
                report.update(status="valid", results=updates)
                return report, generations

    report.update(status="verification_failed", reason=error, results=[
        {"claim_id": claim["claim_id"], "status": "verification_failed", "evidence_ids": []}
        for claim in claims
    ])
    return report, generations


def verify_claims_in_context(
    question: str,
    claims: list[dict[str, Any]],
    passages: list[dict[str, Any]],
    config: dict[str, Any],
    seed: int,
) -> tuple[dict[str, Any], list[Generation]]:
    """Use ordered evidence aliases only inside verifier generation and parsing."""
    passage_ids = [str(passage["passage_id"]) for passage in passages]
    aliases = None
    if config["verification"].get("short_evidence_ids", False):
        if any(not pid.strip() for pid in passage_ids) or len(set(passage_ids)) != len(passage_ids):
            return {
                "status": "verification_failed",
                "reason": "ambiguous_evidence_context",
                "before": [
                    {key: claim[key] for key in ("claim_id", "status", "evidence_ids")}
                    for claim in claims
                ],
                "results": [
                    {"claim_id": claim["claim_id"], "status": "verification_failed", "evidence_ids": []}
                    for claim in claims
                ],
                "attempts": [],
            }, []
        aliases = {f"e{index}": pid for index, pid in enumerate(passage_ids, 1)}
        passages = [
            {**passage, "passage_id": alias}
            for passage, alias in zip(passages, aliases, strict=True)
        ]
        passage_ids = list(aliases)

    return verify_claims_strict(
        question, claims, format_passages(passages), set(passage_ids), config, seed,
        evidence_aliases=aliases,
    )


def apply_verification(parsed: dict[str, Any], report: dict[str, Any]) -> None:
    """Keep the answer schema stable and expose verifier outcomes separately."""
    parsed["meta"]["claim_verification"] = {
        key: report[key] for key in ("status", "results")
    }
    by_id = {result["claim_id"]: result for result in report["results"]}
    for claim in parsed["claims"]:
        result = by_id[claim["claim_id"]]
        claim["status"] = "supported" if result["status"] == "supported" else "unknown"
        claim["evidence_ids"] = result["evidence_ids"]
