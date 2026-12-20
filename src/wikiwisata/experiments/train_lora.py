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
from wikiwisata.experiments.model_registry import model_source, verify_registered_model

REPO_ROOT = Path(__file__).resolve().parents[3]


def load_rows(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def assemble_example(
    prompt_ids: list[int],
    answer_ids: list[int],
    max_length: int,
    keep_head_ratio: float = 0.35,
) -> tuple[torch.Tensor, torch.Tensor] | None:
    """Gabungkan prompt dan jawaban tanpa membuang token jawaban.

    Prompt yang terlalu panjang dipotong di tengah: bagian awal (instruksi) dan
    bagian akhir (pertanyaan) dipertahankan. Mengembalikan ``None`` bila jawaban
    sendiri tidak muat, supaya baris itu dilewati dan tidak menghasilkan label
    kosong yang membuat loss menjadi NaN.
    """
    eos = answer_ids[-1:] if answer_ids else []
    answer = list(answer_ids) + eos
    budget = max_length - len(answer)
    if budget < 64:
        return None
    if len(prompt_ids) > budget:
        head = int(budget * keep_head_ratio)
        tail = budget - head
        prompt_ids = list(prompt_ids[:head]) + list(prompt_ids[-tail:])
    input_ids = list(prompt_ids) + answer
    labels = [-100] * len(prompt_ids) + answer
    return (
        torch.tensor([input_ids], dtype=torch.long),
        torch.tensor([labels], dtype=torch.long),
    )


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

    seed = int(config.get("seed", 13))
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

    verify_registered_model(config)
    model_id = model_source(config)
    revision = str(config["model"].get("revision") or "main")
    output_dir = REPO_ROOT / str(
        config.get("adapter", {}).get("path", "artifacts/ian/adapters/b5")
    )

    if output_dir.exists():
        raise FileExistsError(f"Direktori adapter sudah ada: {output_dir}")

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
        max_memory={0: f"{training.get('gpu_max_memory_gib', 4)}GiB", "cpu": "24GiB"},
        offload_state_dict=True,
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
    model.gradient_checkpointing_enable()
    model.config.use_cache = False
    model.train()

    optimizer = torch.optim.AdamW(
        [param for param in model.parameters() if param.requires_grad],
        lr=float(training.get("lr", 2e-4)),
        weight_decay=0.01,
    )
    max_length = int(training.get("max_length", 1024))
    seq_limit = int(training.get("train_max_sequence", max_length))
    accum = int(training.get("grad_accum", 8))
    epochs = int(epochs if epochs is not None else training.get("epochs", 1))
    loss_values: list[float] = []

    def encode(row: dict[str, Any]) -> tuple[torch.Tensor, torch.Tensor] | None:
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
        ).input_ids
        # Templat penuh berawalan sama dengan prompt, jadi sisanya adalah jawaban.
        answer_ids = full_ids[len(prompt_ids) :] if full_ids[: len(prompt_ids)] == list(prompt_ids) else []
        return assemble_example(prompt_ids, answer_ids, seq_limit)

    random.Random(seed).shuffle(rows)
    total_steps = 0
    skipped = 0
    for epoch in range(epochs):
        interval_loss = 0.0
        interval_seen = 0
        seen = 0
        optimizer.zero_grad(set_to_none=True)
        for step, row in enumerate(rows):
            encoded = encode(row)
            if encoded is None:
                skipped += 1
                continue
            input_ids, labels = encoded
            device = next(model.parameters()).device
            outputs = model(
                input_ids=input_ids.to(device),
                attention_mask=torch.ones_like(input_ids).to(device),
                labels=labels.to(device),
            )
            if not torch.isfinite(outputs.loss):
                skipped += 1
                optimizer.zero_grad(set_to_none=True)
                continue
            loss_values.append(float(outputs.loss.detach()))
            loss = outputs.loss / accum
            loss.backward()
            seen += 1
            interval_seen += 1
            interval_loss += float(outputs.loss.detach())
            if seen % accum == 0:
                torch.nn.utils.clip_grad_norm_(
                    [param for param in model.parameters() if param.requires_grad], 1.0
                )
                optimizer.step()
                optimizer.zero_grad(set_to_none=True)
                total_steps += 1
            if interval_seen >= 20:
                print(
                    f"epoch {epoch + 1} step {step + 1}/{len(rows)} "
                    f"loss {interval_loss / interval_seen:.4f} dilewati {skipped}",
                    flush=True,
                )
                interval_loss = 0.0
                interval_seen = 0
        if seen % accum:
            torch.nn.utils.clip_grad_norm_(
                [param for param in model.parameters() if param.requires_grad], 1.0
            )
            optimizer.step()
            optimizer.zero_grad(set_to_none=True)
            total_steps += 1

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
        "skipped_examples": skipped,
        "loss_initial": loss_values[0] if loss_values else None,
        "loss_final": loss_values[-1] if loss_values else None,
        "loss_mean": sum(loss_values) / len(loss_values) if loss_values else None,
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
