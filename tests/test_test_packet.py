import pytest

from scripts.build_test_packet import build_candidates, validate


def test_build_candidates_prioritises_source_and_dedupes() -> None:
    chosen = build_candidates(
        source_ids=["a", "b"],
        ranked_ids=["b", "c", "d"],
        per_question=3,
        source_limit=2,
    )
    assert chosen == ["a", "b", "c"]


def test_validate_rejects_dev_overlap() -> None:
    rows = [
        {"question_id": "q1", "chunk_id": "c1", "relevance": None},
        {"question_id": "q2", "chunk_id": "c2", "relevance": None},
    ]
    with pytest.raises(ValueError, match="dev"):
        validate(rows, ["q1", "q2"], {"q2"})


def test_validate_rejects_labels_and_missing() -> None:
    rows = [{"question_id": "q1", "chunk_id": "c1", "relevance": 2}]
    with pytest.raises(ValueError, match="label"):
        validate(rows, ["q1"], set())
    with pytest.raises(ValueError, match="tidak cocok"):
        validate([{"question_id": "q1", "chunk_id": "c1", "relevance": None}], ["q1", "q2"], set())
