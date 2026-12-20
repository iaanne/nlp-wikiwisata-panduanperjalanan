"""Canonical model identities are checked before weights can be loaded."""

import hashlib
import json

import pytest

from wikiwisata.experiments.model_registry import verify_registered_model


def test_registry_checks_revision_and_local_bytes(tmp_path):
    expected = {
        "id": "canonical", "revision": "pinned", "tokenizer_revision": "pinned",
        "dtype": "bfloat16", "quantization": "nf4", "thinking": False,
    }
    weights = tmp_path / "model.safetensors"
    weights.write_bytes(b"verified fixture")
    registry = tmp_path / "registry.json"
    registry.write_text(json.dumps({
        "canonical": {**expected, "sha256": {
            weights.name: hashlib.sha256(weights.read_bytes()).hexdigest(),
        }},
    }))
    config = {"model": {**expected, "local_path": str(tmp_path), "registry": str(registry)}}
    assert verify_registered_model(config)[weights.name]
    config["model"]["revision"] = "another revision"
    with pytest.raises(ValueError, match="revision"):
        verify_registered_model(config)
    config["model"]["revision"] = "pinned"
    weights.write_bytes(b"incomplete")
    with pytest.raises(ValueError, match="Hash canonical berbeda"):
        verify_registered_model(config)
