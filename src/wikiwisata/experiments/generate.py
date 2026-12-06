"""Pemanggilan model generator."""

from __future__ import annotations

import json
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

REPO_ROOT = Path(__file__).resolve().parents[3]

_MODEL_CACHE: dict[tuple[str, str, str], tuple[Any, Any]] = {}


@dataclass(frozen=True)
class Generation:
    text: str
    prompt_tokens: int
    output_tokens: int
    latency_ms: float


def _adapter_path(config: dict[str, Any]) -> Path | None:
    adapter = config.get("adapter", {})
    if not adapter.get("enabled"):
        return None
    path = REPO_ROOT / str(adapter.get("path", "artifacts/ian/adapters/b5"))
    if not (path / "adapter_config.json").exists():
        return None
    return path


def load_model(config: dict[str, Any]):
    """Muat tokenizer dan model sekali per proses."""
    model_id = str(config["model"]["id"])
    revision = str(config["model"].get("revision") or "main")
    adapter = _adapter_path(config)
    key = (model_id, revision, str(adapter) if adapter else "")

    if key not in _MODEL_CACHE:
        tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
        model = AutoModelForCausalLM.from_pretrained(
            model_id,
            revision=revision,
            dtype=torch.bfloat16,
            device_map="auto",
        )
        if adapter is not None:
            from peft import PeftModel

            model = PeftModel.from_pretrained(model, adapter)
        model.eval()
        if tokenizer.pad_token_id is None:
            tokenizer.pad_token_id = tokenizer.eos_token_id
        _MODEL_CACHE[key] = (tokenizer, model)

    return _MODEL_CACHE[key]


def _ollama_options(config: dict[str, Any], seed: int) -> dict[str, Any]:
    decoding = config.get("decoding", {})
    budget = config.get("budget", {})
    return {
        "temperature": float(decoding.get("temperature", 0.2)),
        "top_p": float(decoding.get("top_p", 0.95)),
        "num_predict": int(decoding.get("max_new_tokens", 512)),
        "num_ctx": int(budget.get("max_context_tokens", 4096)),
        "seed": int(seed),
    }


def _ollama_generate(
    prompt: str,
    config: dict[str, Any],
    seed: int,
) -> Generation:
    """Hasilkan teks lewat server ollama, untuk model kuantisasi besar."""
    model_id = str(config["model"]["id"])
    base_url = str(config.get("model", {}).get("ollama_url", "http://localhost:11434"))
    timeout = float(config.get("budget", {}).get("timeout_seconds", 120))
    payload = {
        "model": model_id,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": _ollama_options(config, seed),
    }
    if str(config.get("model", {}).get("ollama_format", "")).lower() == "json":
        payload["format"] = "json"
    url = base_url.rstrip("/") + "/api/chat"

    attempts = 3
    started = time.perf_counter()
    data: dict[str, Any] | None = None
    last_error: Exception | None = None
    for attempt in range(attempts):
        body = dict(payload)
        if attempt == attempts - 1:
            body.pop("format", None)
        request = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as error:
            if error.code < 500:
                raise
            last_error = error
            time.sleep(2.0 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
            last_error = error
            time.sleep(2.0 * (attempt + 1))
    if data is None:
        raise RuntimeError(
            f"ollama gagal setelah {attempts} percobaan: {last_error}"
        ) from last_error
    latency_ms = (time.perf_counter() - started) * 1000

    text = str(data.get("message", {}).get("content", "")).strip()
    return Generation(
        text=text,
        prompt_tokens=int(data.get("prompt_eval_count", 0)),
        output_tokens=int(data.get("eval_count", 0)),
        latency_ms=round(latency_ms, 1),
    )


def generate(
    prompt: str,
    config: dict[str, Any],
    seed: int | None = None,
) -> Generation:
    """Hasilkan teks dari prompt dan catat token serta latensi."""
    seed_value = int(seed if seed is not None else config.get("seed", 13))
    if str(config.get("model", {}).get("backend", "transformers")) == "ollama":
        return _ollama_generate(prompt, config, seed_value)

    tokenizer, model = load_model(config)

    messages = [{"role": "user", "content": prompt}]
    chat_prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
    )
    inputs = tokenizer(chat_prompt, return_tensors="pt").to(model.device)
    prompt_tokens = int(inputs["input_ids"].shape[1])

    decoding = config.get("decoding", {})
    temperature = float(decoding.get("temperature", 0.2))
    top_p = float(decoding.get("top_p", 0.95))
    max_new_tokens = int(decoding.get("max_new_tokens", 512))
    do_sample = temperature > 0

    generate_kwargs: dict[str, Any] = {
        "max_new_tokens": max_new_tokens,
        "pad_token_id": tokenizer.pad_token_id,
        "do_sample": do_sample,
    }
    if do_sample:
        generate_kwargs["temperature"] = temperature
        generate_kwargs["top_p"] = top_p

    seed_value = int(seed if seed is not None else config.get("seed", 13))
    torch.manual_seed(seed_value)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed_value)

    started = time.perf_counter()
    with torch.inference_mode():
        output = model.generate(**inputs, **generate_kwargs)
    latency_ms = (time.perf_counter() - started) * 1000

    generated = output[0][prompt_tokens:]
    text = tokenizer.decode(generated, skip_special_tokens=True).strip()

    return Generation(
        text=text,
        prompt_tokens=prompt_tokens,
        output_tokens=int(generated.shape[0]),
        latency_ms=round(latency_ms, 1),
    )
