from scripts.prepare_dev_answer_review import build_packet


def test_packet_masks_model_self_grades_and_preserves_evidence_without_labels():
    question = {"id": "q", "question": "Alamat?", "travel_date": "2026-12-12"}
    output = {"id": "q", "parse_error": None, "retrieved_passage_ids": ["A"],
              "output": {"answer": "Jalan A", "verdict": "answered",
                         "claims": [{"text": "Alamat A", "status": "supported"}],
                         "meta": {"config_id": "B5"}}}
    packet, key = build_packet([question], [{"question_id": "q", "chunk_id": "A", "relevance": 2}],
                               [{"chunk_id": "A", "text": "Alamat A"}], [("B5", [output])])
    assert packet[0]["claims"] == ["Alamat A"]
    assert packet[0]["passages"][0]["text"] == "Alamat A"
    assert all(value is None for value in packet[0]["human_assessment"].values())
    assert "config_id" not in packet[0] and "meta" not in packet[0]
    assert key[0]["run"] == "B5"


def test_existing_annotations_cannot_be_overwritten(tmp_path):
    import pytest

    from scripts.prepare_dev_answer_review import write_once

    path = tmp_path / "review.jsonl"
    write_once(path, "label manusia")
    write_once(path, "label manusia")
    with pytest.raises(ValueError, match="jangan timpa"):
        write_once(path, "label kosong")
    assert path.read_text() == "label manusia"
