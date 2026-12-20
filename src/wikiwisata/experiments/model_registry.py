"""Verify canonical local weights independently of historical model aliases."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from wikiwisata.experiments.manifest import sha256_file

ROOT = Path(__file__).resolve().parents[3]


def model_source(config: dict[str, Any]) -> str:
    return str(config["model"].get("local_path") or config["model"]["id"])


def verify_registered_model(config: dict[str, Any]) -> dict[str, str] | None:
    model = config["model"]
    reference = model.get("registry")
    if not reference:
        return None
    records = json.loads((ROOT / reference).read_text())
    registry = records["canonical"]
    for key in ("id", "revision", "tokenizer_revision", "dtype", "quantization", "thinking"):
        if model.get(key) != registry[key]:
            raise ValueError(f"Canonical model berbeda dari registry: {key}")
    source = Path(model_source(config))
    actual = {}
    for name, expected in registry["sha256"].items():
        path = source / name
        if not path.is_file():
            raise FileNotFoundError(f"Resource canonical tidak ada: {path}")
        actual[name] = sha256_file(path)
        if actual[name] != expected:
            raise ValueError(f"Hash canonical berbeda: {name}")
    retrieval = config.get("retrieval", {})
    if retrieval.get("enabled") and retrieval.get("backend") == "hybrid_rerank":
        reranker = records["reranker"]
        reranker_path = Path(retrieval["reranker_model"])
        for name, expected in reranker["sha256"].items():
            if sha256_file(reranker_path / name) != expected:
                raise ValueError(f"Hash reranker berbeda: {name}")
    return actual
