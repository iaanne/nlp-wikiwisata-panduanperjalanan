"""Parsing dan validasi output model."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from jsonschema import ValidationError

from wikiwisata.experiments.schema import validate

# Match whole JSON strings first so repairing bare IDs cannot change answer text.
_JSON_STRING_OR_BARE_PASSAGE_ID = re.compile(
    r'(?P<string>"(?:[^"\\]|\\.)*")'
    r'|(?P<bare>(?<![\w:])\d+:\d+:(?:fixed|section|listing|hierarchical):\d+(?::\d+)?)'
    r'(?![\w:])'
)


class ParseError(ValueError):
    """Output model bukan JSON yang bisa dibaca."""


def extract_json(raw: str) -> dict[str, Any]:
    text = raw.strip()
    if text.startswith("```"):
        opening, newline, body = text.partition("\n")
        if not newline:
            raise ParseError(f"Code fence tanpa isi: {opening}")
        text = body.rsplit("```", 1)[0].strip()

    start = text.find("{")
    if start == -1:
        raise ParseError("Tidak ada objek JSON di output")

    candidate = text[start:]
    decoder = json.JSONDecoder()
    try:
        data, _ = decoder.raw_decode(candidate)
    except json.JSONDecodeError as initial_error:
        repaired = _JSON_STRING_OR_BARE_PASSAGE_ID.sub(
            lambda match: json.dumps(match["bare"]) if match["bare"] else match[0],
            candidate,
        )
        if repaired == candidate:
            raise ParseError(f"JSON rusak: {initial_error}") from initial_error
        try:
            data, _ = decoder.raw_decode(repaired)
        except json.JSONDecodeError as exc:
            raise ParseError(f"JSON rusak: {exc}") from exc
    return data


def parse_answer(raw: str, schema_path: str | Path) -> dict[str, Any]:
    data = extract_json(raw)
    validate(data, schema_path)
    return data


def raw_schema_valid(raw: Any, schema_path: str | Path) -> bool:
    """Check the entire original output before extraction, normalization or repair."""
    if not isinstance(raw, str):
        return False
    try:
        validate(json.loads(raw), schema_path)
    except (json.JSONDecodeError, ValidationError):
        return False
    return True

TOP_LEVEL_FIELDS = (
    "answer",
    "claims",
    "citations",
    "verdict",
    "abstain_reason",
    "tool_calls",
    "meta",
)

VERDICT_ALIASES = {
    "abstained": "abstain",
    "abstention": "abstain",
}

DEFAULT_ABSTAIN_REASON = "Model memilih abstain tanpa alasan."


def _answer_text(value: Any) -> str:
    """Ambil teks jawaban dari bentuk string, daftar, atau objek klausa."""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        clauses = value.get("clauses")
        if isinstance(clauses, list):
            return " ".join(
                text
                for text in (
                    _answer_text(clause.get("text"))
                    for clause in clauses
                    if isinstance(clause, dict)
                )
                if text
            )
        for key in ("text", "answer"):
            if key in value:
                return _answer_text(value[key])
        return ""
    if isinstance(value, list):
        return " ".join(text for text in map(_answer_text, value) if text)
    return ""


def _claims_text(value: Any) -> str:
    """Gabungkan teks klaim sebagai jawaban ketika field answer hilang."""
    if not isinstance(value, list):
        return ""
    return " ".join(
        str(claim.get("text", "")).strip()
        for claim in value
        if isinstance(claim, dict) and str(claim.get("text", "")).strip()
    )


def normalize_answer(
    data: dict[str, Any],
) -> tuple[dict[str, Any], list[str]]:
    """Isi field kosong yang hilang tanpa mengubah isi jawaban."""
    normalized: list[str] = []

    if "answer" not in data and "answers" in data:
        data["answer"] = data.pop("answers")
        normalized.append("answer<-answers")

    if "answer" in data:
        text = _answer_text(data["answer"])
        if text != data["answer"]:
            data["answer"] = text
            normalized.append("answer:text")

    verdict = data.get("verdict")
    if verdict not in ("answered", "abstain"):
        mapped = VERDICT_ALIASES.get(str(verdict).strip().lower())
        if mapped is None:
            mapped = (
                "answered" if str(data.get("answer") or "").strip() else "abstain"
            )
        data["verdict"] = mapped
        normalized.append(f"verdict:{verdict}->{mapped}")

    if data.get("verdict") == "answered" and not str(data.get("answer") or "").strip():
        claims_text = _claims_text(data.get("claims"))
        if claims_text:
            data["answer"] = claims_text
            normalized.append("answer<-claims")
        else:
            data["verdict"] = "abstain"
            normalized.append("verdict:answered->abstain")

    if "answer" not in data:
        data["answer"] = ""
        normalized.append("answer")

    for key in list(data):
        if key not in TOP_LEVEL_FIELDS:
            data.pop(key)
            normalized.append(f"dropped:{key}")

    for key, default in (
        ("claims", []),
        ("citations", []),
        ("tool_calls", []),
        ("abstain_reason", None),
    ):
        if key not in data:
            data[key] = default
            normalized.append(key)

    if "meta" not in data:
        data["meta"] = {
            "config_id": "",
            "prompt_id": "",
            "prompt_version": "",
        }
        normalized.append("meta")
    elif isinstance(data["meta"], dict):
        for key in ("config_id", "prompt_id", "prompt_version"):
            if key not in data["meta"]:
                data["meta"][key] = ""
                normalized.append(f"meta.{key}")

    if data.get("verdict") == "abstain" and not str(
        data.get("abstain_reason") or ""
    ).strip():
        data["abstain_reason"] = DEFAULT_ABSTAIN_REASON
        normalized.append("abstain_reason")

    claims = data.get("claims")
    if isinstance(claims, list):
        for index, claim in enumerate(claims):
            if isinstance(claim, dict) and "evidence_ids" not in claim:
                claim["evidence_ids"] = []
                normalized.append(f"claims[{index}].evidence_ids")

    data["citations"] = _clean_citations(data.get("citations"), normalized)
    data["claims"] = _clean_claims(data.get("claims"), normalized)

    return data, normalized


CITATION_FIELDS = ("passage_id", "doc_id", "rev_id", "title", "section")
CLAIM_FIELDS = ("claim_id", "text", "status", "evidence_ids")


def _clean_citations(value: Any, normalized: list[str]) -> list[dict[str, Any]]:
    """Buang sitasi yang fieldnya tidak sesuai skema."""
    if not isinstance(value, list):
        return []
    cleaned: list[dict[str, Any]] = []
    for citation in value:
        if not isinstance(citation, dict) or not all(
            key in citation for key in CITATION_FIELDS
        ):
            normalized.append("citations:dropped")
            continue
        item = {key: citation[key] for key in CITATION_FIELDS}
        for key in ("passage_id", "doc_id", "title", "section"):
            item[key] = str(item[key])
        try:
            item["rev_id"] = int(item["rev_id"])
        except (TypeError, ValueError):
            normalized.append("citations:dropped")
            continue
        cleaned.append(item)
    if cleaned != value:
        normalized.append("citations:trimmed")
    return cleaned


def _clean_claims(value: Any, normalized: list[str]) -> list[dict[str, Any]]:
    """Buang klaim yang fieldnya tidak sesuai skema."""
    if not isinstance(value, list):
        return []
    cleaned: list[dict[str, Any]] = []
    for claim in value:
        if not isinstance(claim, dict) or not all(
            key in claim for key in CLAIM_FIELDS
        ):
            normalized.append("claims:dropped")
            continue
        item = {key: claim[key] for key in CLAIM_FIELDS}
        item["claim_id"] = str(item["claim_id"])
        if not isinstance(item["evidence_ids"], list):
            item["evidence_ids"] = []
            normalized.append("claims:evidence_ids")
        item["evidence_ids"] = [
            str(value).strip()
            for value in item["evidence_ids"]
            if str(value).strip()
        ]
        cleaned.append(item)
    if cleaned != value:
        normalized.append("claims:trimmed")
    return cleaned


def parse_answer_with_normalization(
    raw: str,
    schema_path: str | Path,
) -> tuple[dict[str, Any], list[str]]:
    data = extract_json(raw)
    data, normalized = normalize_answer(data)
    validate(data, schema_path)
    return data, normalized
