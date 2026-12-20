import json
from pathlib import Path

import pytest
from jsonschema import ValidationError

from wikiwisata.experiments.parse import (
    ParseError,
    normalize_answer,
    parse_answer,
    parse_answer_with_normalization,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas/answer.schema.json"

VALID = {
    "answer": "Keraton buka pukul 08.00.",
    "claims": [
        {
            "claim_id": "c1",
            "text": "Keraton buka pukul 08.00.",
            "status": "supported",
            "evidence_ids": ["p1"],
        }
    ],
    "citations": [
        {
            "passage_id": "p1",
            "doc_id": "Yogyakarta",
            "rev_id": 1,
            "title": "Yogyakarta",
            "section": "Lihat",
        }
    ],
    "verdict": "answered",
    "abstain_reason": None,
    "tool_calls": [],
    "meta": {
        "config_id": "B4",
        "prompt_id": "b4_answer",
        "prompt_version": "1.0.0",
    },
}


def test_valid_json():
    assert parse_answer(json.dumps(VALID), SCHEMA) == VALID


def test_code_fence():
    raw = "```json\n" + json.dumps(VALID) + "\n```"
    assert parse_answer(raw, SCHEMA) == VALID


def test_text_before_json():
    raw = "Berikut jawabannya:\n" + json.dumps(VALID)
    assert parse_answer(raw, SCHEMA) == VALID


def test_broken_json():
    with pytest.raises(ParseError):
        parse_answer("{rusak", SCHEMA)


def test_schema_violation():
    bad = dict(VALID)
    del bad["verdict"]
    with pytest.raises(ValidationError):
        parse_answer(json.dumps(bad), SCHEMA)


def test_normalize_fills_missing_empty_fields():
    data, normalized = normalize_answer({"verdict": "abstain"})
    assert data["citations"] == []
    assert data["tool_calls"] == []
    assert "citations" in normalized


def test_normalize_answers_alias():
    data, normalized = normalize_answer(
        {"verdict": "answered", "answers": {"text": "Nasi campur."}}
    )
    assert data["answer"] == "Nasi campur."
    assert "answers" not in data
    assert "answer<-answers" in normalized


def test_normalize_answer_clauses():
    data, _ = normalize_answer(
        {
            "verdict": "answered",
            "answer": {
                "clauses": [
                    {"claim_id": "c1", "text": "Hotel murah di Malioboro."},
                    {"claim_id": "c2", "text": "Tarif sekitar Rp300.000."},
                ]
            },
        }
    )
    assert data["answer"] == "Hotel murah di Malioboro. Tarif sekitar Rp300.000."


def test_normalize_answer_from_claims():
    data, normalized = normalize_answer(
        {
            "verdict": "answered",
            "claims": [
                {"claim_id": "c1", "text": "Keraton buka 08.00.", "status": "supported", "evidence_ids": []}
            ],
        }
    )
    assert data["answer"] == "Keraton buka 08.00."
    assert "answer<-claims" in normalized


def test_normalize_verdict_alias():
    data, _ = normalize_answer({"verdict": "abstained", "answer": "Tidak tahu."})
    assert data["verdict"] == "abstain"


def test_normalize_coerces_evidence_ids_to_string():
    data, _ = normalize_answer(
        {
            "verdict": "answered",
            "answer": "x",
            "claims": [
                {"claim_id": "c1", "text": "x", "status": "supported", "evidence_ids": [1055]}
            ],
        }
    )
    assert data["claims"][0]["evidence_ids"] == ["1055"]


def test_normalize_drops_unknown_fields():
    data, normalized = normalize_answer(
        {"verdict": "answered", "answer": "x", "status_klaim": "supported"}
    )
    assert "status_klaim" not in data
    assert "dropped:status_klaim" in normalized


def test_normalize_abstain_reason_default():
    data, normalized = normalize_answer({"verdict": "abstain"})
    assert data["abstain_reason"]
    assert "abstain_reason" in normalized


def test_normalized_output_passes_schema():
    raw = json.dumps(
        {
            "verdict": "abstained",
            "answers": {"text": "Tidak ada data harga tiket."},
        }
    )
    data, _ = parse_answer_with_normalization(raw, SCHEMA)
    assert data["verdict"] == "abstain"
    assert data["abstain_reason"]


def test_repair_bare_passage_id_preserves_quoted_answer_verbatim():
    from wikiwisata.experiments.parse import extract_json

    raw = '{"answer":"Rujukan: 12:34:fixed:0","citations":[12:34:fixed:0]}'
    assert extract_json(raw) == {
        "answer": "Rujukan: 12:34:fixed:0", "citations": ["12:34:fixed:0"]
    }


def test_empty_fence_is_reported_as_parse_error():
    from wikiwisata.experiments.parse import extract_json

    with pytest.raises(ParseError, match="Code fence"):
        extract_json("```json")


def test_raw_schema_compliance_excludes_wrapping_and_repairs():
    from wikiwisata.experiments.parse import raw_schema_valid

    raw = json.dumps(VALID)
    assert raw_schema_valid(raw, SCHEMA)
    assert not raw_schema_valid("Here's the answer: " + raw, SCHEMA)
    assert not raw_schema_valid(raw[:-1], SCHEMA)
