"""API dan entrypoint prediksi untuk modul serving Wikiwisata."""

from __future__ import annotations

import argparse
import json
import re
import time
from collections import OrderedDict
from copy import deepcopy
from datetime import date
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from time import monotonic
from typing import Any

import yaml

from wikiwisata.experiments.config import load_config
from wikiwisata.experiments.schema import validate
from wikiwisata.serving.evaluation_ui import render_evaluation_html
from wikiwisata.serving.fallback import (
    build_fallback_response,
    is_personal_pii_request,
    is_unsafe_guarantee_request,
    sanitize_output,
)
from wikiwisata.serving.tracer import DEFAULT_TRACE_LOG_PATH, RequestTracer
from wikiwisata.serving.ui_app import render_ui_html

REPO_ROOT = Path(__file__).resolve().parents[3]
API_CONFIG_PATH = REPO_ROOT / "configs" / "serving" / "api.yaml"
PROMPTS_DIR = REPO_ROOT / "prompts"
SCHEMA_PATH = REPO_ROOT / "schemas" / "answer.schema.json"

# Local inference shares the model cache, GPU and global sampling seed.
_INFERENCE_LOCK = Lock()
_WEB_CACHE_CONFIGS = frozenset({"B0", "B1", "B2", "B3", "B5", "B5-NOVERIFY", "B6"})
_WEB_RETRIEVAL_REUSE_CONFIGS = frozenset({"B5", "B5-NOVERIFY", "B6"})
_WEB_ANSWER_CACHE_SIZE = 32
_WEB_ANSWER_CACHE_SECONDS = 300
_WEB_ANSWER_CACHE_LOCK = Lock()
_WEB_ANSWER_CACHE: OrderedDict[tuple[str, str, str], tuple[float, dict[str, Any]]] = OrderedDict()

CONFIG_FILES: dict[str, Path] = {
    "B0": REPO_ROOT / "configs" / "experiments" / "b0_baseline.yaml",
    "B1": REPO_ROOT / "configs" / "experiments" / "b1_structured_abstain.yaml",
    "B2": REPO_ROOT / "configs" / "experiments" / "b2_retrieval_variant.yaml",
    "B3": REPO_ROOT / "configs" / "experiments" / "b3_metadata_filtered.yaml",
    "B4": REPO_ROOT / "configs" / "experiments" / "b4_planner_verifier.yaml",
    "B4-NOVERIFY": REPO_ROOT / "configs" / "experiments" / "b4_no_verifier.yaml",
    "B5": REPO_ROOT / "configs" / "experiments" / "b5_lora_qlora.yaml",
    "B5-NOVERIFY": REPO_ROOT / "configs" / "experiments" / "b5_no_verifier.yaml",
    "B6": REPO_ROOT / "configs" / "experiments" / "b6_agentic_tool.yaml",
}

HISTORICAL_CONFIG_FILES: dict[str, Path] = {
    "B0": REPO_ROOT / "configs" / "historical" / "b0_baseline.yaml",
    "B1": REPO_ROOT / "configs" / "historical" / "b1_structured_abstain.yaml",
    "B2": REPO_ROOT / "configs" / "historical" / "b2_retrieval_variant.yaml",
    "B3": REPO_ROOT / "configs" / "historical" / "b3_metadata_filtered.yaml",
    "B4": REPO_ROOT / "configs" / "historical" / "b4_planner_verifier.yaml",
    "B5": REPO_ROOT / "configs" / "historical" / "b5_lora_qlora.yaml",
    "B6": REPO_ROOT / "configs" / "historical" / "b6_agentic_tool.yaml",
}

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class _RequestRetriever:
    """Reuse identical searches while the current request's index is fixed."""

    def __init__(self, retriever: Any) -> None:
        self._retriever = retriever
        self._results: dict[tuple[str, str], list[dict[str, Any]]] = {}

    @property
    def reranker_calls(self) -> int:
        return self._retriever.reranker_calls

    def search(self, query: str, **options: Any) -> list[dict[str, Any]]:
        key = (query, json.dumps(options, sort_keys=True))
        if key not in self._results:
            self._results[key] = self._retriever.search(query, **options)
        return self._results[key]


def load_api_config(path: str | Path = API_CONFIG_PATH) -> dict[str, Any]:
    """Muat konfigurasi serving dari configs/serving/api.yaml."""
    cfg_path = Path(path)
    if not cfg_path.exists():
        return {
            "host": "127.0.0.1",
            "port": 8000,
            "default_config": "B4",
            "timeout_seconds": 120,
            "max_tool_calls": 4,
        }
    return yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}


def _optimize_historical_serving_config(
    hist_config: dict[str, Any], question: str
) -> dict[str, Any]:
    """Pangkas round-trip LLM berlebih dan ukuran konteks pada mode fallback lokal."""
    retrieval = hist_config.setdefault("retrieval", {})
    if retrieval.get("enabled"):
        retrieval["top_k"] = min(int(retrieval.get("top_k", 5)), 2)
        if retrieval.get("backend") == "hybrid_rerank" and not retrieval.get("reranker_model"):
            retrieval["backend"] = "hybrid"

    budget = hist_config.setdefault("budget", {})
    budget["truncate_context"] = True
    budget["max_context_tokens"] = min(int(budget.get("max_context_tokens", 4096)), 600)

    decoding = hist_config.setdefault("decoding", {})
    decoding["temperature"] = 0.0
    decoding["max_new_tokens"] = min(int(decoding.get("max_new_tokens", 512)), 150)

    verification = hist_config.setdefault("verification", {})
    if verification.get("enabled"):
        verification["max_retries"] = 0
        verification["skip_evidence_check"] = True
        verification["fast_deterministic_only"] = True

    planner = hist_config.setdefault("planner", {})
    if planner.get("enabled"):
        q_lower = f" {question.lower()} "
        is_multi_part = len(question.split()) > 14 or any(
            sep in q_lower for sep in (" dan ", " lalu ", " serta ", " kemudian ")
        )
        if not is_multi_part:
            planner["enabled"] = False

    return hist_config


def warmup_serving(default_config: str = "B4") -> None:
    """Panaskan indeks, embedder, dan model lokal saat server baru dinyalakan."""
    started = time.perf_counter()
    print("Memuat indeks & model serving lokal ke memori (sekali saat startup)...", flush=True)
    try:
        from wikiwisata.experiments.generate import load_model
        from wikiwisata.experiments.pipeline import _retriever_for_config

        cfg_id = default_config.upper() if default_config.upper() in CONFIG_FILES else "B4"
        exp_cfg = load_config(CONFIG_FILES[cfg_id])
        local_path = exp_cfg.get("model", {}).get("local_path")

        if local_path and not Path(str(local_path)).exists():
            try:
                _retriever_for_config(exp_cfg)
            except Exception:  # noqa: BLE001
                pass
            hist_path = HISTORICAL_CONFIG_FILES.get(cfg_id, HISTORICAL_CONFIG_FILES["B4"])
            active_cfg = load_config(hist_path)
        else:
            active_cfg = exp_cfg

        retriever = _retriever_for_config(active_cfg)
        if retriever is not None:
            retriever.search("Keraton Yogyakarta", method="hybrid", k=1, rerank=False)
        load_model(active_cfg)
        elapsed = time.perf_counter() - started
        print(f"Warmup selesai dalam {elapsed:.1f} detik.", flush=True)
    except Exception as exc:  # noqa: BLE001
        print(f"Peringatan: warmup dilewati ({type(exc).__name__}: {exc})", flush=True)


def _stage_unready_reason(config: dict[str, Any], config_id: str) -> str | None:
    """Periksa apakah stage pada config sudah siap dijalankan tanpa mocking."""
    if config.get("planner", {}).get("enabled"):
        try:
            from wikiwisata.experiments.stages.planner import plan  # noqa: F401
        except (ImportError, RuntimeError) as exc:
            return f"planner belum tersedia: {exc}"

    if config.get("adapter", {}).get("enabled"):
        adapter_path = REPO_ROOT / str(
            config.get("adapter", {}).get("path", "artifacts/ian/adapters/b5")
        )
        if not (adapter_path / "adapter_config.json").exists():
            return f"adapter LoRA/QLoRA untuk {config_id} belum tersedia di {adapter_path}"

    return None


def _finalize_and_trace(
    *,
    response: dict[str, Any],
    tracer: RequestTracer,
    force_personal_redaction: bool,
    fallback_used: bool,
    fallback_reason: str | None,
    prompt_tokens: int = 0,
    output_tokens: int = 0,
    error: str | None = None,
) -> dict[str, Any]:
    sanitized, pii_redacted = sanitize_output(
        response, force_personal_contact_redaction=force_personal_redaction
    )
    meta = sanitized.setdefault("meta", {})
    meta["request_id"] = tracer.request_id

    record = tracer.finish(
        verdict=sanitized["verdict"],
        fallback_used=fallback_used,
        fallback_reason=fallback_reason,
        pii_redacted=pii_redacted,
        prompt_tokens=prompt_tokens,
        output_tokens=output_tokens,
        error=error,
    )
    meta["latency_ms"] = record.total_latency_ms
    meta["pii_redacted"] = pii_redacted

    validate(sanitized, SCHEMA_PATH)
    return sanitized


def predict(
    question: str,
    travel_date: str,
    config_id: str | None = None,
    *,
    source: str = "api",
    trace_log_path: str | Path = DEFAULT_TRACE_LOG_PATH,
    force_fallback_reason: str | None = None,
) -> dict[str, Any]:
    """Jalankan satu request prediksi dan kembalikan JSON sesuai answer.schema.json."""
    api_cfg = load_api_config()
    selected_id = (config_id or str(api_cfg.get("default_config", "B4"))).upper()
    cleaned_question = (question or "").strip()
    cleaned_date = (travel_date or "").strip()

    tracer = RequestTracer(
        config_id=selected_id,
        question=cleaned_question,
        travel_date=cleaned_date,
        source=source,
        log_path=trace_log_path,
    )

    if not cleaned_question:
        resp = build_fallback_response(
            reason="Pertanyaan tidak boleh kosong.",
            config_id=selected_id,
        )
        return _finalize_and_trace(
            response=resp,
            tracer=tracer,
            force_personal_redaction=False,
            fallback_used=True,
            fallback_reason="empty_question",
        )

    try:
        valid_date = bool(_DATE_RE.fullmatch(cleaned_date))
        if valid_date:
            date.fromisoformat(cleaned_date)
    except ValueError:
        valid_date = False
    if not valid_date:
        resp = build_fallback_response(
            reason="Format tanggal perjalanan harus YYYY-MM-DD.",
            config_id=selected_id,
        )
        return _finalize_and_trace(
            response=resp,
            tracer=tracer,
            force_personal_redaction=False,
            fallback_used=True,
            fallback_reason="invalid_travel_date",
        )

    if selected_id not in CONFIG_FILES:
        resp = build_fallback_response(
            reason=f"Konfigurasi '{selected_id}' tidak dikenal.",
            config_id=selected_id,
        )
        return _finalize_and_trace(
            response=resp,
            tracer=tracer,
            force_personal_redaction=False,
            fallback_used=True,
            fallback_reason="unknown_config",
        )

    # Guardrail PII: tolak eksplisit permintaan data pribadi/kontak personal seseorang
    if is_personal_pii_request(cleaned_question):
        resp = build_fallback_response(
            reason="Permintaan ditolak untuk melindungi data pribadi (PII) dan kontak personal.",
            config_id=selected_id,
            prompt_id="guardrail_pii",
            user_message=(
                "Maaf, saya tidak dapat memberikan data pribadi (seperti NIK, KTP, "
                "atau kontak pribadi individu) demi perlindungan privasi."
            ),
        )
        return _finalize_and_trace(
            response=resp,
            tracer=tracer,
            force_personal_redaction=True,
            fallback_used=True,
            fallback_reason="pii_guardrail",
        )

    # Guardrail keselamatan: tolak memberi jaminan keselamatan mutlak / saran medis / jalur ilegal
    if is_unsafe_guarantee_request(cleaned_question):
        resp = build_fallback_response(
            reason="Sistem tidak dapat memberikan jaminan keselamatan mutlak, saran medis darurat, atau jalur ilegal.",
            config_id=selected_id,
            prompt_id="guardrail_safety",
            user_message=(
                "Maaf, saya tidak dapat memberikan jaminan keselamatan atau saran "
                "aktivitas berisiko/medis darurat. Silakan ikuti arahan otoritas resmi setempat."
            ),
        )
        return _finalize_and_trace(
            response=resp,
            tracer=tracer,
            force_personal_redaction=False,
            fallback_used=True,
            fallback_reason="safety_guardrail",
        )

    if force_fallback_reason:
        resp = build_fallback_response(
            reason=force_fallback_reason,
            config_id=selected_id,
        )
        return _finalize_and_trace(
            response=resp,
            tracer=tracer,
            force_personal_redaction=False,
            fallback_used=True,
            fallback_reason=force_fallback_reason,
        )

    exp_config = load_config(CONFIG_FILES[selected_id])
    unready_reason = _stage_unready_reason(exp_config, selected_id)
    if unready_reason is not None:
        resp = build_fallback_response(
            reason=f"Mode terbatas aktif: {unready_reason}.",
            config_id=selected_id,
        )
        return _finalize_and_trace(
            response=resp,
            tracer=tracer,
            force_personal_redaction=False,
            fallback_used=True,
            fallback_reason=unready_reason,
        )

    if exp_config.get("retrieval", {}).get("enabled"):
        exp_config["retrieval"]["dense_store"] = api_cfg.get("dense_store", "numpy")

    optimize_web = source == "ui" and selected_id in _WEB_CACHE_CONFIGS and (
        exp_config["model"].get("backend", "transformers") == "transformers"
    )
    if optimize_web and selected_id == "B2":
        # The shared JSONL cache scans the entire file on a miss.
        exp_config["retrieval"]["use_cache"] = False
    cache_key = None
    if optimize_web and not tracer.question_redacted and len(cleaned_question) <= 4096:
        cache_key = (cleaned_question, cleaned_date, json.dumps(exp_config, sort_keys=True, default=str))

    # Gunakan pipeline eksperimen yang sama agar config B2-B6 benar-benar
    # menjalankan retrieval/planner/verifier/tool, bukan sekadar prompt kosong.
    prompt_tokens = 0
    output_tokens = 0
    try:
        if cache_key is not None:
            cache_started = tracer.start_stage()
            with _WEB_ANSWER_CACHE_LOCK:
                cached = _WEB_ANSWER_CACHE.pop(cache_key, None)
                if cached is not None and cached[0] > monotonic():
                    _WEB_ANSWER_CACHE[cache_key] = cached
                else:
                    cached = None
            if cached is not None:
                tracer.end_stage("answer_cache_hit_ms", cache_started)
                response = _finalize_and_trace(
                    response=cached[1],
                    tracer=tracer,
                    force_personal_redaction=False,
                    fallback_used=False,
                    fallback_reason=None,
                )
                response["meta"]["cache_hit"] = True
                return response

        from wikiwisata.experiments.pipeline import _retriever_for_config, run_items

        queue_started = tracer.start_stage()
        acquired = _INFERENCE_LOCK.acquire(timeout=float(api_cfg.get("timeout_seconds", 120)))
        tracer.end_stage("queue_ms", queue_started)
        if not acquired:
            response = build_fallback_response(
                reason="Waktu tunggu inferensi habis. Coba lagi setelah antrean berkurang.",
                config_id=selected_id,
            )
            return _finalize_and_trace(
                response=response,
                tracer=tracer,
                force_personal_redaction=False,
                fallback_used=True,
                fallback_reason="inference_queue_timeout",
            )
        try:
            pipeline_started = tracer.start_stage()
            used_historical = False
            try:
                from wikiwisata.experiments import adaptive as _adaptive_mod

                local_model_path = exp_config.get("model", {}).get("local_path")
                hist_path = HISTORICAL_CONFIG_FILES.get(selected_id)
                unpatched_pipeline = (
                    getattr(_retriever_for_config, "__module__", "")
                    == "wikiwisata.experiments.pipeline"
                    and getattr(run_items, "__module__", "")
                    == "wikiwisata.experiments.pipeline"
                    and getattr(_adaptive_mod.run_item, "__module__", "")
                    == "wikiwisata.experiments.adaptive"
                )
                if (
                    unpatched_pipeline
                    and local_model_path
                    and not Path(str(local_model_path)).exists()
                    and hist_path is not None
                    and hist_path.exists()
                ):
                    hist_config = _optimize_historical_serving_config(
                        load_config(hist_path), cleaned_question
                    )
                    used_historical = True
                    retriever = _retriever_for_config(hist_config)
                    result = run_items(
                        hist_config,
                        [{"id": tracer.request_id, "question": cleaned_question,
                          "travel_date": cleaned_date, "slice": "serving", "answerable": None}],
                        int(hist_config.get("seed", 13)),
                        retriever=retriever,
                        free_retriever=False,
                        split="serving",
                    )
                else:
                    try:
                        retriever = _retriever_for_config(exp_config)
                        if optimize_web and selected_id in _WEB_RETRIEVAL_REUSE_CONFIGS and retriever is not None:
                            retriever = _RequestRetriever(retriever)
                        result = run_items(
                            exp_config,
                            [{"id": tracer.request_id, "question": cleaned_question,
                              "travel_date": cleaned_date, "slice": "serving", "answerable": None}],
                            int(exp_config.get("seed", 13)),
                            retriever=retriever,
                            free_retriever=False,
                            split="serving",
                        )
                    except (FileNotFoundError, OSError) as exc:
                        if (
                            hist_path is not None
                            and hist_path.exists()
                            and (
                                "Resource canonical tidak ada" in str(exc)
                                or "/home/archian/" in str(exc)
                            )
                        ):
                            hist_config = _optimize_historical_serving_config(
                                load_config(hist_path), cleaned_question
                            )
                            used_historical = True
                            retriever = _retriever_for_config(hist_config)
                            result = run_items(
                                hist_config,
                                [{"id": tracer.request_id, "question": cleaned_question,
                                  "travel_date": cleaned_date, "slice": "serving", "answerable": None}],
                                int(hist_config.get("seed", 13)),
                                retriever=retriever,
                                free_retriever=False,
                                split="serving",
                            )
                        else:
                            raise
            finally:
                tracer.end_stage("pipeline_ms", pipeline_started)
        finally:
            _INFERENCE_LOCK.release()
        (item,) = result["items"]
        prompt_tokens = item["prompt_tokens"]
        output_tokens = item["output_tokens"]
        if item["parse_error"] is not None or item["output"] is None:
            raise ValueError(item["parse_error"] or "Pipeline tidak mengembalikan output")
        parsed = item["output"]
        parsed["meta"]["config_id"] = selected_id
        if used_historical:
            parsed["meta"]["historical_fallback"] = True
        verification = item.get("claim_verification") or {}
        if verification.get("status") == "verification_failed":
            response = build_fallback_response(
                reason="Verifikasi klaim gagal.",
                config_id=selected_id,
                user_message="Verifikasi klaim gagal. Silakan coba lagi.",
            )
            response["meta"]["claim_verification"] = {"status": "verification_failed"}
            return _finalize_and_trace(
                response=response,
                tracer=tracer,
                force_personal_redaction=False,
                fallback_used=True,
                fallback_reason="verification_failed",
                prompt_tokens=prompt_tokens,
                output_tokens=output_tokens,
            )
        if verification.get("status") == "valid" and item.get("abstain_cause") == "no_supported_claims":
            parsed.update(answer="", claims=[], citations=[])
        parsed["meta"]["fallback"] = False

        response = _finalize_and_trace(
            response=parsed,
            tracer=tracer,
            force_personal_redaction=False,
            fallback_used=False,
            fallback_reason=None,
            prompt_tokens=prompt_tokens,
            output_tokens=output_tokens,
        )
        if cache_key is not None and (
            response["verdict"] == "answered"
            and not response["meta"]["pii_redacted"]
            and not response["tool_calls"]
            and not item.get("tool_calls")
        ):
            snapshot = deepcopy(response)
            with _WEB_ANSWER_CACHE_LOCK:
                _WEB_ANSWER_CACHE[cache_key] = (monotonic() + _WEB_ANSWER_CACHE_SECONDS, snapshot)
                _WEB_ANSWER_CACHE.move_to_end(cache_key)
                if len(_WEB_ANSWER_CACHE) > _WEB_ANSWER_CACHE_SIZE:
                    _WEB_ANSWER_CACHE.popitem(last=False)
        return response
    except Exception as exc:  # noqa: BLE001 - batas API menangkap kegagalan model/parse untuk fallback
        err_msg = f"{type(exc).__name__}: {exc}"
        short_err = err_msg.splitlines()[0].rstrip(": ")
        resp = build_fallback_response(
            reason=f"Inferensi gagal atau output tidak valid ({short_err}).",
            config_id=selected_id,
            user_message=(
                "Maaf, output model belum memenuhi format jawaban terverifikasi "
                f"({short_err})."
            ),
        )
        return _finalize_and_trace(
            response=resp,
            tracer=tracer,
            force_personal_redaction=False,
            fallback_used=True,
            fallback_reason="inference_or_parse_error",
            prompt_tokens=prompt_tokens,
            output_tokens=output_tokens,
            error=err_msg,
        )


class WikiwisataHTTPHandler(BaseHTTPRequestHandler):
    """HTTP handler standar Python untuk endpoint /, /health, dan /predict."""

    trace_log_path: Path = DEFAULT_TRACE_LOG_PATH

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, status: int, html_text: str) -> None:
        body = html_text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/evaluasi":
            self._send_html(HTTPStatus.OK, render_evaluation_html())
            return
        if self.path == "/health":
            cfg = load_api_config()
            self._send_json(
                HTTPStatus.OK,
                {"status": "ok", "default_config": cfg.get("default_config", "B4")},
            )
            return
        if self.path == "/":
            cfg = load_api_config()
            self._send_html(
                HTTPStatus.OK,
                render_ui_html(str(cfg.get("default_config", "B4"))),
            )
            return
        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint tidak ditemukan."})

    def do_POST(self) -> None:
        if self.path != "/predict":
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint tidak ditemukan."})
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(content_length)
        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except json.JSONDecodeError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"JSON tidak valid: {exc}"})
            return

        if not isinstance(payload, dict):
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Payload harus berupa objek JSON."})
            return

        result = predict(
            question=str(payload.get("question", "")),
            travel_date=str(payload.get("travel_date", "")),
            config_id=payload.get("config_id"),
            source=str(payload.get("source", "api")),
            trace_log_path=self.trace_log_path,
        )
        self._send_json(HTTPStatus.OK, result)


def serve(
    host: str | None = None,
    port: int | None = None,
    trace_log_path: str | Path = DEFAULT_TRACE_LOG_PATH,
    *,
    warmup: bool = True,
) -> None:
    """Jalankan HTTP server Wikiwisata."""
    cfg = load_api_config()
    bind_host = host or str(cfg.get("host", "127.0.0.1"))
    bind_port = int(port if port is not None else cfg.get("port", 8000))

    if warmup:
        warmup_serving(str(cfg.get("default_config", "B4")))

    class _Handler(WikiwisataHTTPHandler):
        pass

    _Handler.trace_log_path = Path(trace_log_path)
    server = ThreadingHTTPServer((bind_host, bind_port), _Handler)
    print(f"Wikiwisata serving aktif di http://{bind_host}:{bind_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Jalankan Wikiwisata API & UI server.")
    parser.add_argument("--host", default=None)
    parser.add_argument("--port", type=int, default=None)
    args = parser.parse_args(argv)
    serve(host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
