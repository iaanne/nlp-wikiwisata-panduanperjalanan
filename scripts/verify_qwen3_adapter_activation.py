"""Verify the existing Qwen3 adapter in the normal loader without retraining."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict
from pathlib import Path

import torch
from safetensors.torch import load_file

from wikiwisata.experiments.config import adapter_weights, load_config
from wikiwisata.experiments.generate import load_model
from wikiwisata.experiments.manifest import sha256_file

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    cfg = load_config(ROOT / "configs/experiments/b5_lora_qlora.yaml")
    weights = adapter_weights(cfg, ROOT)
    manifest_path = weights.parent / "adapter_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    assert sha256_file(weights) == manifest["adapter_hash"]
    dataset = ROOT / manifest["dataset"]
    assert sha256_file(dataset) == manifest["dataset_hash"]
    assert all(math.isfinite(manifest[key]) for key in ("loss_initial", "loss_final", "loss_mean"))
    tensors = load_file(weights)
    assert all(torch.isfinite(value).all() for value in tensors.values())
    nonzero_b = sum(bool(torch.count_nonzero(value)) for key, value in tensors.items()
                    if "lora_B" in key)
    assert nonzero_b
    del tensors
    torch.cuda.reset_peak_memory_stats()
    tokenizer, model = load_model(cfg)
    status_before = asdict(model.get_model_status())
    assert status_before["enabled"] is True and status_before["active_adapters"] == ["default"]
    layers = model.get_layer_status()
    assert all(layer.enabled and layer.active_adapters == ["default"] for layer in layers)
    prompt = "Jawab singkat dalam bahasa Indonesia. Apa yang bisa dikunjungi saat wisata?"
    chat = tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}], tokenize=False, add_generation_prompt=True,
    )
    inputs = tokenizer(chat, return_tensors="pt").to(model.device)
    model.eval()
    with torch.inference_mode():
        enabled = model(**inputs).logits[:, -1, :].float().cpu()
        with model.disable_adapter():
            status_disabled = asdict(model.get_model_status())
            disabled = model(**inputs).logits[:, -1, :].float().cpu()
        enabled_again = model(**inputs).logits[:, -1, :].float().cpu()
    difference = (enabled - disabled).abs()
    assert status_disabled["enabled"] is False
    assert float(difference.max()) > 0
    assert torch.equal(enabled, enabled_again)
    report = {
        "adapter_manifest": manifest,
        "adapter_file_sha256": sha256_file(weights),
        "adapter_config_sha256": sha256_file(weights.parent / "adapter_config.json"),
        "finite_tensors": len(load_file(weights)),
        "nonzero_lora_B_tensors": nonzero_b,
        "status_enabled": status_before,
        "status_disabled": status_disabled,
        "adapter_layers": len(layers),
        "all_adapter_layers_on_cuda": all(
            any(str(device).startswith("cuda") for device in layer.devices.get("default", []))
            for layer in layers
        ),
        "probe": prompt,
        "max_absolute_logit_difference": float(difference.max()),
        "mean_absolute_logit_difference": float(difference.mean()),
        "enabled_restored_exactly": torch.equal(enabled, enabled_again),
        "peak_cuda_allocated_mib": torch.cuda.max_memory_allocated() / 2**20,
        "peak_cuda_reserved_mib": torch.cuda.max_memory_reserved() / 2**20,
        "scope": "adapter activation and finite trained tensors, without factual grading or training",
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
