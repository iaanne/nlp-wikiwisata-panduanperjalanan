from pathlib import Path

import pytest
import yaml

from wikiwisata.experiments.config import adapter_weights, load_config

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = ROOT / "configs/experiments"
ABLATIONS = ROOT / "configs/ablations"


def test_core_b0_to_b5_share_base_model() -> None:
    names = (
        "b0_baseline",
        "b1_structured_abstain",
        "b2_retrieval_variant",
        "b3_metadata_filtered",
        "b4_planner_verifier",
        "b5_lora_qlora",
    )
    configs = [load_config(EXPERIMENTS / f"{name}.yaml") for name in names]
    assert all(config["model"] == configs[0]["model"] for config in configs)


def test_qwen3_parent_and_adapter_share_inference_conditions() -> None:
    parent = load_config(EXPERIMENTS / "b4_qwen3_4b_qlora_v4.yaml")
    adapted = load_config(EXPERIMENTS / "b5_qwen3_4b_qlora_v4_512.yaml")
    for key in ("model", "retrieval", "prompt", "prompt_modules", "budget", "decoding"):
        assert parent[key] == adapted[key], key


def test_enabled_adapter_requires_weights_and_supported_backend(tmp_path: Path) -> None:
    config = {
        "model": {"id": "qwen"},
        "adapter": {"enabled": True, "path": "."},
    }
    (tmp_path / "adapter_config.json").write_text("{}")
    with pytest.raises(FileNotFoundError, match="Bobot adapter"):
        adapter_weights(config, tmp_path)
    weights = tmp_path / "adapter_model.safetensors"
    weights.touch()
    assert adapter_weights(config, tmp_path) == weights
    config["model"]["backend"] = "ollama"
    with pytest.raises(ValueError, match="Backend"):
        adapter_weights(config, tmp_path)


def test_ollama_variants_declare_ollama_backend() -> None:
    variants = sorted(EXPERIMENTS.glob("b*_ollama.yaml"))
    assert variants, "Varian ollama tidak ditemukan"
    for path in variants:
        config = load_config(path)
        assert str(config["model"].get("backend")) == "ollama", path.name


def test_answer_retry_is_per_config() -> None:
    retry = load_config(EXPERIMENTS / "b4_combined_ollama.yaml")
    noretry = load_config(EXPERIMENTS / "b4_combined_noretry_ollama.yaml")
    plain = load_config(EXPERIMENTS / "b4_planner_verifier.yaml")
    assert retry["verification"]["answer_retry"] is True
    assert noretry["verification"]["answer_retry"] is False
    assert plain["verification"].get("answer_retry", False) is False


def test_b2_and_b3_reuse_b1_prompt() -> None:
    b1 = load_config(EXPERIMENTS / "b1_structured_abstain.yaml")
    b2 = load_config(EXPERIMENTS / "b2_retrieval_variant.yaml")
    b3 = load_config(EXPERIMENTS / "b3_metadata_filtered.yaml")
    assert b2["prompt"] == b1["prompt"]
    assert b3["prompt"] == b1["prompt"]


def test_ablation_variants_change_one_key() -> None:
    for path in sorted(ABLATIONS.glob("a*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        for variant in data["variants"]:
            assert len(variant["changed"]) == 1, (
                f"{path.name}:{variant['name']} mengubah lebih dari satu variabel"
            )


def test_canonical_registry_rejects_foreign_adapter(tmp_path):
    import json

    config = {
        "model": {"id": "Qwen/Qwen3-4B-Instruct-2507", "registry": "registry.json",
                  "revision": "pinned"},
        "adapter": {"enabled": True, "path": "."},
    }
    (tmp_path / "adapter_config.json").write_text("{}")
    (tmp_path / "adapter_model.safetensors").write_bytes(b"fixture")
    record = tmp_path / "adapter_manifest.json"
    record.write_text(json.dumps({"base_model": "Qwen/Qwen2.5-1.5B-Instruct",
                                 "revision": "pinned"}))
    with pytest.raises(ValueError, match="Adapter tidak cocok"):
        adapter_weights(config, tmp_path)
    record.write_text(json.dumps({"base_model": config["model"]["id"], "revision": "pinned"}))
    assert adapter_weights(config, tmp_path).name == "adapter_model.safetensors"
