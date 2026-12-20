"""A failed run can continue from complete, identity-checked item output."""

import json

import pytest

from wikiwisata.experiments import pipeline
from wikiwisata.experiments.harness import _checkpointed_run


def test_resume_skips_saved_items_and_rejects_different_input(tmp_path, monkeypatch):
    config = {"id": "B0"}
    manifest = {"run_id": "checkpoint-test", "split": "dev", "seed": 13, "config_hash": "same"}
    (tmp_path / "manifest.json").write_text(json.dumps(manifest))
    items = [{"id": value} for value in ("q1", "q2")]
    monkeypatch.setattr(pipeline, "load_split", lambda split: items)
    monkeypatch.setattr(pipeline, "_retriever_for_config", lambda cfg: None)
    monkeypatch.setattr(pipeline, "summarize", lambda rows, *args: {"count": len(rows)})

    def piece(item):
        return {"id": item["id"], "config_id": "B0", "seed": 13, "slice": "easy",
                "prompt_tokens": 1, "output_tokens": 1, "latency_ms": 1,
                "parse_error": None, "output": {"verdict": "answered"}}

    def interrupted(config, items, seed, *, on_item, **kwargs):
        on_item(piece(items[0]))
        raise RuntimeError("worker stopped")

    monkeypatch.setattr(pipeline, "run_items", interrupted)
    with pytest.raises(RuntimeError, match="worker stopped"):
        _checkpointed_run(config, manifest, tmp_path, resume=False)
    assert not (tmp_path / "outputs.jsonl").exists()
    prefix = json.loads((tmp_path / "outputs.checkpoint.jsonl").read_text())
    assert prefix["id"] == "q1"

    with pytest.raises(ValueError, match="Input resume berbeda: config_hash"):
        _checkpointed_run(config, {**manifest, "config_hash": "different"}, tmp_path, resume=True)

    def remaining(config, items, seed, *, on_item, **kwargs):
        assert items == [{"id": "q2"}]
        on_item(piece(items[0]))

    monkeypatch.setattr(pipeline, "run_items", remaining)
    result = _checkpointed_run(config, manifest, tmp_path, resume=True)
    assert [row["id"] for row in result["items"]] == ["q1", "q2"]
    assert result["summary"] == {"count": 2}
    with pytest.raises(ValueError, match="Run sudah selesai"):
        _checkpointed_run(config, manifest, tmp_path, resume=True)


def test_checkpoint_reranker_requires_complete_snapshot(tmp_path):
    from wikiwisata.experiments.harness import _local_safetensor_hashes

    snapshot = tmp_path / "blob-revision"
    snapshot.mkdir()
    tokenizer = snapshot / "tokenizer.json"
    tokenizer.write_text("{}")
    (snapshot / "model.safetensors.partial").write_bytes(b"partial")
    with pytest.raises(ValueError, match="Tidak ada safetensors"):
        _local_safetensor_hashes(snapshot)

    (snapshot / "model.safetensors").write_bytes(b"fixture")
    before = _local_safetensor_hashes(snapshot)
    assert set(before) == {"tokenizer.json", "model.safetensors"}
    tokenizer.write_text('{"changed": true}')
    after = _local_safetensor_hashes(snapshot)
    assert before["tokenizer.json"] != after["tokenizer.json"]
    assert before["model.safetensors"] == after["model.safetensors"]
