"""Muat konfigurasi eksperimen dan gabungkan dengan base."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml

SPLIT_FILES = {
    "smoke": "smoke_yogyakarta.jsonl",
    "dev": "questions_dev.jsonl",
    "test": "test.jsonl",
}


def adapter_weights(config: dict[str, Any], repo_root: Path) -> Path | None:
    """Resolve the weights for an enabled PEFT adapter before evaluation."""
    adapter = config.get("adapter", {})
    if not adapter.get("enabled"):
        return None
    model = config["model"]
    if model.get("backend", "transformers") != "transformers" or str(
        model["id"]
    ).endswith(".gguf"):
        raise ValueError("Backend ini tidak mendukung adapter PEFT proyek.")
    directory = repo_root / str(adapter.get("path", "artifacts/ian/adapters/b5"))
    if not (directory / "adapter_config.json").is_file():
        raise FileNotFoundError(f"Konfigurasi adapter tidak ditemukan: {directory}")
    for filename in ("adapter_model.safetensors", "adapter_model.bin"):
        weights = directory / filename
        if weights.is_file():
            if model.get("registry"):
                import json

                manifest_path = directory / "adapter_manifest.json"
                if not manifest_path.is_file():
                    raise FileNotFoundError(f"Manifest adapter canonical tidak ada: {directory}")
                manifest = json.loads(manifest_path.read_text())
                accepted_bases = {str(model["id"]), str(model.get("local_path", ""))}
                if (manifest.get("base_model") not in accepted_bases
                    or manifest.get("revision") != model.get("revision")):
                    raise ValueError("Adapter tidak cocok dengan base/revisi canonical")
            return weights
    raise FileNotFoundError(f"Bobot adapter tidak ditemukan: {directory}")


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = deepcopy(base)
    for key, value in override.items():
        if (
            key in result
            and isinstance(result[key], dict)
            and isinstance(value, dict)
        ):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = deepcopy(value)
    return result


def load_config(path: str | Path) -> dict[str, Any]:
    """Muat YAML dan gabungkan rantai `extends` secara rekursif."""
    config_path = Path(path).resolve()
    data = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Config harus berupa mapping: {config_path}")  # noqa: TRY004 - preserve caller contract

    parent = data.pop("extends", None)
    if parent is None:
        return data

    parent_path = (config_path.parent / str(parent)).resolve()
    return _deep_merge(load_config(parent_path), data)


def flatten(data: dict[str, Any], prefix: str = "") -> dict[str, Any]:
    """Ratifikasi nested dict menjadi kunci bertitik."""
    result: dict[str, Any] = {}
    for key, value in data.items():
        full_key = f"{prefix}.{key}" if prefix else str(key)
        if isinstance(value, dict):
            result.update(flatten(value, full_key))
        else:
            result[full_key] = value
    return result
