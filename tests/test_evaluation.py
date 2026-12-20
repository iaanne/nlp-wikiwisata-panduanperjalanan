import json
from pathlib import Path

from wikiwisata.evaluation.answer_metrics import evaluate


def _write(path: Path, rows: list[dict]) -> Path:
    path.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n",
        encoding="utf-8",
    )
    return path


def test_evaluate_computes_evidence_and_verdict(tmp_path: Path) -> None:
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    _write(
        run_dir / "outputs.jsonl",
        [
            {
                "id": "q1",
                "config_id": "B4",
                "retrieved_passage_ids": ["A"],
                "output": {
                    "verdict": "answered",
                    "citations": [{"passage_id": "A"}, {"passage_id": "C"}],
                    "claims": [
                        {"claim_id": "c1", "status": "supported"},
                        {"claim_id": "c2", "status": "unknown"},
                    ],
                },
            },
            {
                "id": "q2",
                "config_id": "B4",
                "retrieved_passage_ids": ["D"],
                "output": {"verdict": "abstain", "citations": [], "claims": []},
            },
            {
                "id": "q3",
                "config_id": "B4",
                "retrieved_passage_ids": ["A"],
                "output": {"verdict": "abstain", "citations": [], "claims": []},
            },
            {
                "id": "q4",
                "config_id": "B4",
                "retrieved_passage_ids": ["D"],
                "output": {"verdict": "answered", "citations": [], "claims": []},
            },
        ],
    )
    qrels = _write(
        tmp_path / "qrels.jsonl",
        [
            {"question_id": "q1", "chunk_id": "A", "relevance": 2},
            {"question_id": "q1", "chunk_id": "B", "relevance": 1},
            {"question_id": "q1", "chunk_id": "C", "relevance": 0},
            {"question_id": "q2", "chunk_id": "D", "relevance": 0},
            {"question_id": "q4", "chunk_id": "D", "relevance": 0},
        ],
    )
    questions = _write(
        tmp_path / "questions.jsonl",
        [
            {"id": "q1", "slice": "easy", "answerable": True},
            {"id": "q2", "slice": "no_evidence", "answerable": False},
            {"id": "q3", "slice": "easy", "answerable": True},
            {"id": "q4", "slice": "no_evidence", "answerable": False},
        ],
    )

    result = evaluate(run_dir, qrels, questions)
    overall = result["overall"]

    assert overall["items"] == 4
    assert overall["answerable_answered"] == 1
    assert overall["correct_abstain"] == 1
    assert overall["false_refusal"] == 1
    assert overall["false_answer"] == 1
    assert overall["evidence_recall"] == 0.5
    assert overall["must_recall"] == 1.0
    assert overall["citation_precision"] == 0.5
    assert overall["citation_recall"] == 0.5
    assert overall["claim_support_rate"] == 0.5
    assert overall["abstain_precision"] == 0.5
    assert overall["abstain_recall"] == 0.5
    assert overall["temporal_accuracy"] is None

    q1 = next(row for row in result["per_item"] if row["id"] == "q1")
    assert q1["evidence_recall"] == 0.5
    assert q1["outcome"] == "answer"

    q2 = next(row for row in result["per_item"] if row["id"] == "q2")
    assert q2["evidence_recall"] is None
    assert q2["outcome"] == "correct_abstain"

    assert set(result["per_slice"]) == {"easy", "no_evidence"}


def test_evaluate_computes_temporal_verdict_accuracy(tmp_path: Path) -> None:
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    _write(
        run_dir / "outputs.jsonl",
        [
            {
                "id": "q1",
                "config_id": "B4",
                "retrieved_passage_ids": ["A"],
                "output": {"verdict": "answered", "citations": [], "claims": []},
            },
            {
                "id": "q2",
                "config_id": "B4",
                "retrieved_passage_ids": ["A"],
                "output": {"verdict": "abstain", "citations": [], "claims": []},
            },
            {
                "id": "q3",
                "config_id": "B4",
                "retrieved_passage_ids": ["A"],
                "output": {"verdict": "abstain", "citations": [], "claims": []},
            },
        ],
    )
    qrels = _write(tmp_path / "qrels.jsonl", [])
    questions = _write(
        tmp_path / "questions.jsonl",
        [
            {"id": "q1", "slice": "temporal_conflict", "answerable": True},
            {"id": "q2", "slice": "temporal_conflict", "answerable": True},
            {"id": "q3", "slice": "temporal_conflict", "answerable": False},
        ],
    )

    result = evaluate(run_dir, qrels, questions)
    # q1 menjawab, q2 false refusal, q3 abstain tepat; fakta belum dinilai.
    assert result["overall"]["temporal_verdict_accuracy"] == 0.6667
    assert result["overall"]["temporal_accuracy"] is None
    assert result["overall"]["correct_answer"] is None
    assert result["overall"]["abstain_precision"] == 0.5
    assert result["overall"]["abstain_recall"] == 1.0


def test_evaluate_ignores_unresolved_qrels(tmp_path: Path) -> None:
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    _write(
        run_dir / "outputs.jsonl",
        [
            {
                "id": "q1",
                "config_id": "B4",
                "retrieved_passage_ids": ["A"],
                "output": {"verdict": "answered", "citations": [], "claims": []},
            }
        ],
    )
    qrels = _write(
        tmp_path / "qrels.jsonl",
        [
            {"question_id": "q1", "chunk_id": "A", "relevance": None},
            {"question_id": "q1", "chunk_id": "B", "relevance": 2},
        ],
    )
    questions = _write(
        tmp_path / "questions.jsonl",
        [{"id": "q1", "slice": "easy", "answerable": True}],
    )

    result = evaluate(run_dir, qrels, questions)
    assert result["overall"]["evidence_recall"] == 0.0
    assert result["overall"]["must_recall"] == 0.0


def test_wrong_or_partial_answers_and_self_support_do_not_establish_correctness(tmp_path):
    run = tmp_path / "run"
    run.mkdir()
    outputs = [
        {"id": name, "output": {"verdict": "answered", "answer": text,
         "claims": [{"status": "supported"}], "citations": [{"passage_id": "A"}]}}
        for name, text in [("wrong", "Kota khayalan"), ("partial", "Hanya alamat"),
                           ("hallucination", "Harga 999 tanpa bukti")]
    ]
    _write(run / "outputs.jsonl", outputs)
    questions = _write(tmp_path / "questions.jsonl", [
        {"id": x["id"], "answerable": True} for x in outputs])
    qrels = _write(tmp_path / "qrels.jsonl", [
        {"question_id": x["id"], "chunk_id": "A", "relevance": 2} for x in outputs])
    result = evaluate(run, qrels, questions)
    assert result["metric_schema_version"] == 2
    assert result["content_assessment"]["status"] == "not_assessed"
    assert result["overall"]["answerable_answered"] == 3
    assert result["overall"]["correct_answer"] is None
    assert result["overall"]["answer_correctness"] is None
    assert result["overall"]["citation_precision"] == 1.0
    assert result["overall"]["claim_support_rate"] == 1.0


def test_parse_failures_are_not_false_refusals_or_false_answers(tmp_path):
    run = tmp_path / "run"
    run.mkdir()
    _write(run / "outputs.jsonl", [
        {"id": "a", "output": None, "parse_error": "invalid JSON"},
        {"id": "b", "output": None, "parse_error": "invalid JSON"},
        {"id": "c", "output": {"verdict": "invalid"}},
        {"id": "d", "output": {"verdict": "abstain"}},
    ])
    questions = _write(tmp_path / "questions.jsonl", [
        {"id": k, "answerable": k in {"a", "c"}} for k in "abcd"])
    qrels = _write(tmp_path / "qrels.jsonl", [])
    overall = evaluate(run, qrels, questions)["overall"]
    assert overall["parse_failures"] == 2
    assert overall["invalid_verdict"] == 1
    assert overall["false_refusal"] == overall["false_answer"] == 0
    assert overall["correct_abstain"] == 1
    assert overall["abstain_precision"] == 1.0
    assert overall["abstain_recall"] == 0.5  # all unanswerable items, including a parse failure
    assert overall["verdict_accuracy"] == 0.25  # failures stay in this denominator


def test_rejects_duplicate_or_unknown_ids_and_missing_answerability(tmp_path):
    import pytest

    run = tmp_path / "run"
    run.mkdir()
    qrels = _write(tmp_path / "qrels.jsonl", [])
    questions = _write(tmp_path / "questions.jsonl", [{"id": "a", "answerable": True}])
    for rows in [[{"id": "a"}, {"id": "a"}], [{"id": "unknown"}]]:
        _write(run / "outputs.jsonl", rows)
        with pytest.raises(ValueError):
            evaluate(run, qrels, questions)
    _write(questions, [{"id": "a"}])
    _write(run / "outputs.jsonl", [{"id": "a"}])
    with pytest.raises(TypeError, match="answerable"):
        evaluate(run, qrels, questions)
