import json
from pathlib import Path

from scripts.build_b5_dataset import (
    build_completion,
    excluded_docs,
    grounded,
    question_overlap,
)


def test_excluded_docs_reads_source_doc_id(tmp_path: Path) -> None:
    path = tmp_path / "q.jsonl"
    path.write_text(
        json.dumps({"id": "q1", "source_doc_id": "1000:34489"})
        + "\n"
        + json.dumps({"id": "q2"})
        + "\n",
        encoding="utf-8",
    )
    assert excluded_docs([path]) == {"1000:34489"}


def test_grounded_rejects_outside_answer() -> None:
    passage = "Kota Arang terkenal dengan banyaknya kuil Jain dan Hindu."
    assert grounded("Kota Arang terkenal dengan kuil Jain", passage)
    assert not grounded("Kota ini terkenal dengan pantai dan menyelam", passage)


def test_question_overlap_detects_near_duplicate() -> None:
    benchmark = ["Berapa harga tiket masuk Candi Borobudur?"]
    assert question_overlap("Berapa harga tiket masuk Candi Borobudur?", benchmark)
    assert not question_overlap("Di mana letak Kuil Bagh Deval?", benchmark)


def test_completion_matches_answer_schema() -> None:
    from jsonschema import validate

    root = Path(__file__).resolve().parents[1]
    schema = json.loads((root / "schemas/answer.schema.json").read_text())
    data = build_completion("Kota Arang berada di Chhattisgarh.")
    data["claims"][0]["evidence_ids"] = ["1"]
    validate(data, schema)
