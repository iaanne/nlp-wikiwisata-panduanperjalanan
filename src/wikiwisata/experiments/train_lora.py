"""Latih adapter LoRA/QLoRA untuk B5 dari dataset SFT."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any

import torch
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
)

from wikiwisata.experiments.config import load_config
from wikiwisata.experiments.manifest import sha256_file

REPO_ROOT = Path(__file__).resolve().parents[3]


def load_rows(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def train(
    config_path: str | Path,
    data_path: str | Path | None = None,
    limit: int | None = None,
    epochs: int | None = None,
) -> Path:
    config = load_config(config_path)
    training = config.get("training", {})
    data_file = Path(data_path or training.get("data", "data/training/b5_sft.jsonl"))
    rows = load_rows(data_file)
    if limit:
        rows = rows[:limit]
    if not rows:
        raise ValueError(f"Dataset kosong: {data_file}")

    model_id = str(config["model"]["id"])
    revision = str(config["model"].get("revision") or "main")
    output_dir = REPO_ROOT / str(
        config.get("adapter", {}).get("path", "artifacts/ian/adapters/b5")
    )

    tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token_id = tokenizer.eos_token_id

    quant = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,
    )
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        revision=revision,
        quantization_config=quant,
        dtype=torch.bfloat16,
        device_map="auto",
    )
    model = prepare_model_for_kbit_training(model)
    lora = LoraConfig(
        r=int(training.get("lora_r", 8)),
        lora_alpha=int(training.get("lora_alpha", 16)),
        lora_dropout=float(training.get("lora_dropout", 0.05)),
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    )
    model = get_peft_model(model, lora)
    model.train()

    optimizer = torch.optim.AdamW(
        [param for param in model.parameters() if param.requires_grad],
        lr=float(training.get("lr", 2e-4)),
        weight_decay=0.01,
    )
    max_length = int(training.get("max_length", 1024))
    accum = int(training.get("grad_accum", 8))
    epochs = int(epochs if epochs is not None else training.get("epochs", 1))
    seed = int(config.get("seed", 13))

    def encode(row: dict[str, Any]) -> tuple[torch.Tensor, torch.Tensor]:
        prompt_ids = tokenizer(
            tokenizer.apply_chat_template(
                [{"role": "user", "content": row["prompt"]}],
                tokenize=False,
                add_generation_prompt=True,
            ),
            add_special_tokens=False,
        ).input_ids
        full_ids = tokenizer(
            tokenizer.apply_chat_template(
                [
                    {"role": "user", "content": row["prompt"]},
                    {"role": "assistant", "content": row["completion"]},
                ],
                tokenize=False,
            ),
            add_special_tokens=False,
            truncation=True,
            max_length=max_length,
        ).input_ids
        labels = list(full_ids)
        for index in range(min(len(prompt_ids), len(labels))):
            labels[index] = -100
        return (
            torch.tensor([full_ids], dtype=torch.long),
            torch.tensor([labels], dtype=torch.long),
        )

    random.Random(seed).shuffle(rows)
    total_steps = 0
    for epoch in range(epochs):
        running = 0.0
        optimizer.zero_grad(set_to_none=True)
        for step, row in enumerate(rows):
            input_ids, labels = encode(row)
            device = next(model.parameters()).device
            outputs = model(
                input_ids=input_ids.to(device),
                attention_mask=torch.ones_like(input_ids).to(device),
                labels=labels.to(device),
            )
            loss = outputs.loss / accum
            loss.backward()
            running += float(outputs.loss)
            if (step + 1) % accum == 0 or step + 1 == len(rows):
                optimizer.step()
                optimizer.zero_grad(set_to_none=True)
                total_steps += 1
            if (step + 1) % 20 == 0:
                print(
                    f"epoch {epoch + 1} step {step + 1}/{len(rows)} "
                    f"loss {running / min(step + 1, 20):.4f}",
                    flush=True,
                )
                running = 0.0

    output_dir.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)
    adapter_file = output_dir / "adapter_model.safetensors"
    manifest = {
        "adapter_hash": sha256_file(adapter_file) if adapter_file.exists() else None,
        "base_model": model_id,
        "revision": revision,
        "examples": len(rows),
        "epochs": epochs,
        "optimizer_steps": total_steps,
        "seed": seed,
        "dataset": str(data_file),
        "dataset_hash": sha256_file(data_file),
    }
    (output_dir / "adapter_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return output_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config",
        type=Path,
        default=REPO_ROOT / "configs/experiments/b5_lora_qlora.yaml",
    )
    parser.add_argument("--data", type=Path)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--epochs", type=int)
    args = parser.parse_args(argv)

    output = train(args.config, args.data, args.limit, args.epochs)
    print(f"Adapter disimpan di {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
