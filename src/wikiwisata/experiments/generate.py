"""Pemanggilan model generator."""

from __future__ import annotations

import json
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

from wikiwisata.experiments.config import adapter_weights
from wikiwisata.experiments.model_registry import model_source, verify_registered_model

REPO_ROOT = Path(__file__).resolve().parents[3]

_MODEL_CACHE: dict[tuple[str, ...], tuple[Any, Any]] = {}


@dataclass(frozen=True)
class Generation:
    text: str
    prompt_tokens: int
    output_tokens: int
    latency_ms: float
    termination: dict[str, Any] | None = None



def termination_observation(token_ids: list[int], eos_ids: int | list[int] | None,
                            max_new_tokens: int) -> dict[str, Any]:
    """Record token evidence, without claiming an unavailable provider finish reason."""
    eos = [] if eos_ids is None else ([eos_ids] if isinstance(eos_ids, int) else list(eos_ids))
    ended_eos = bool(token_ids and token_ids[-1] in eos)
    at_cap = len(token_ids) >= max_new_tokens
    reason = "eos_at_length_limit" if ended_eos and at_cap else (
        "eos" if ended_eos else "length_limit" if at_cap else "unknown")
    return {"provider_finish_reason": None, "observed_stop": reason,
            "generated_tokens": len(token_ids), "max_new_tokens": max_new_tokens,
            "at_token_cap": at_cap, "ended_with_eos": ended_eos,
            "eos_token_ids": eos, "last_token_id": token_ids[-1] if token_ids else None}


def load_model(config: dict[str, Any]):
    """Muat tokenizer dan model sekali per proses."""
    model_id = model_source(config)
    weights = adapter_weights(config, REPO_ROOT)
    if model_id.endswith(".gguf"):
        from llama_cpp import Llama
        model = Llama(model_path=model_id, n_ctx=int(config.get("budget", {}).get("num_ctx", 4096)), n_gpu_layers=0, verbose=False)
        tokenizer = None
        _MODEL_CACHE[(model_id, "", "llama_cpp")] = (tokenizer, model)
        return tokenizer, model
    revision = str(config["model"].get("revision") or "main")
    adapter = weights.parent if weights else None
    quantization = str(config.get("model", {}).get("quantization", "")).lower()
    key = (model_id, revision, str(adapter) if adapter else "")
    key = (*key, quantization)

    if key not in _MODEL_CACHE:
        verify_registered_model(config)
        tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
        model_kwargs: dict[str, Any] = {
            "revision": revision,
            "dtype": torch.bfloat16,
            "device_map": "auto",
        }
        if quantization in {"nf4", "4bit", "qlora"}:
            model_kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.bfloat16,
                bnb_4bit_use_double_quant=True,
            )
        model = AutoModelForCausalLM.from_pretrained(model_id, **model_kwargs)
        if adapter is not None:
            from peft import PeftModel

            model = PeftModel.from_pretrained(model, adapter)
        model.eval()
        if config["model"].get("registry"):
            devices = {str(parameter.device) for parameter in model.parameters()}
            if devices != {"cuda:0"} or not model.is_loaded_in_4bit:
                raise ValueError(f"Canonical memerlukan NF4 seluruhnya di GPU: {devices}")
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
        "num_ctx": int(budget.get("num_ctx", budget.get("max_context_tokens", 4096))),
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
        adapter_weights(config, REPO_ROOT)
        return _ollama_generate(prompt, config, seed_value)

    tokenizer, model = load_model(config)
    if str(config.get("model", {}).get("backend", "transformers")) == "llama_cpp":
        decoding = config.get("decoding", {})
        started = time.perf_counter()
        response_format = {"type": "json_object"} if config.get("model", {}).get("ollama_format") == "json" else None
        result = model.create_chat_completion(messages=[{"role": "user", "content": prompt}], max_tokens=int(decoding.get("max_new_tokens", 512)), temperature=float(decoding.get("temperature", 0.2)), top_p=float(decoding.get("top_p", 0.95)), seed=seed_value, response_format=response_format)
        content = str(result["choices"][0]["message"].get("content", ""))
        usage = result.get("usage", {})
        return Generation(content, int(usage.get("prompt_tokens", 0)), int(usage.get("completion_tokens", 0)), round((time.perf_counter() - started) * 1000, 1))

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
        if "top_k" in decoding:
            generate_kwargs["top_k"] = int(decoding["top_k"])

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
        termination=termination_observation(
            generated.tolist(), model.generation_config.eos_token_id, max_new_tokens),
    )
