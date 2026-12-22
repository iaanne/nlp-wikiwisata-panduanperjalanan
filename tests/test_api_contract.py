"""Tes kontrak API, fallback mode terbatas, UI HTML, dan pencatatan trace."""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event

from wikiwisata.experiments.schema import validate
from wikiwisata.serving.api import load_api_config, predict
from wikiwisata.serving.fallback import build_fallback_response
from wikiwisata.serving.ui_app import render_ui_html

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "answer.schema.json"


def test_load_api_config_defaults() -> None:
    cfg = load_api_config()
    assert cfg["host"] == "127.0.0.1"
    assert int(cfg["port"]) == 8000
    assert cfg["default_config"] == "B4"


def test_fallback_response_matches_answer_schema() -> None:
    resp = build_fallback_response(reason="Retrieval gagal", config_id="B4")
    validate(resp, SCHEMA_PATH)
    assert resp["verdict"] == "abstain"
    assert resp["abstain_reason"] == "Retrieval gagal"
    assert resp["meta"]["fallback"] is True


def test_predict_unready_stage_triggers_real_fallback_and_trace(tmp_path: Path) -> None:
    trace_file = tmp_path / "traces.jsonl"
    resp = predict(
        question="Jam buka Keraton Yogyakarta?",
        travel_date="2026-12-01",
        config_id="B4",
        source="pytest",
        trace_log_path=trace_file,
        force_fallback_reason="pipeline belum siap",
    )
    validate(resp, SCHEMA_PATH)
    assert resp["verdict"] == "abstain"
    assert resp["meta"]["fallback"] is True
    assert "request_id" in resp["meta"]

    lines = trace_file.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    trace = json.loads(lines[0])
    assert trace["request_id"] == resp["meta"]["request_id"]
    assert trace["config_id"] == "B4"
    assert trace["fallback_used"] is True
    assert trace["verdict"] == "abstain"


def test_predict_rejects_empty_question_and_bad_date(tmp_path: Path) -> None:
    trace_file = tmp_path / "traces.jsonl"

    empty_q = predict("", "2026-12-01", config_id="B0", trace_log_path=trace_file)
    validate(empty_q, SCHEMA_PATH)
    assert empty_q["verdict"] == "abstain"

    bad_date = predict("Jam buka?", "01-12-2026", config_id="B0", trace_log_path=trace_file)
    validate(bad_date, SCHEMA_PATH)
    assert bad_date["verdict"] == "abstain"


def test_ui_html_contains_required_elements() -> None:
    html_doc = render_ui_html(default_config="B4")
    assert "Wikiwisata" in html_doc
    assert "Asisten rencana perjalanan" in html_doc
    assert 'id="travel_date_select"' in html_doc
    assert 'id="config_id"' in html_doc
    assert 'id="chat-thread"' in html_doc
    assert 'value="B4" selected' in html_doc
    assert 'href="/evaluasi"' in html_doc


def test_evaluation_page_contains_required_metrics():
    from wikiwisata.serving.evaluation_ui import render_evaluation_html

    page = render_evaluation_html()
    for label in (
        "Dense retrieval", "BM25", "Hybrid retrieval", "reranking", "Metadata filtering",
        "Recall@5", "Recall@10", "nDCG@10", "MRR@10", "Human annotation",
        "adjudication", "Repeatability", "0,4818", "27/27", "3.375 keluaran",
        "55/59 klaim", "0,8451", "253 pasangan",
    ):
        assert label in page


def test_predict_b2_uses_real_pipeline_retrieval_wiring(tmp_path, monkeypatch):
    from wikiwisata.experiments import pipeline
    from wikiwisata.experiments.generate import Generation
    from wikiwisata.serving import api

    class Retriever:
        _encoder = None
        _reranker = None

        def search(self, question, **kwargs):
            assert question == "Jam buka?"
            return [{"passage_id": "p-test", "text": "PENANDA_EVIDENCE jam 09.00",
                     "title": "Fixture", "doc_id": "1:1", "revision_id": 1}]

    called = []
    def retriever_for_config(config):
        assert config["retrieval"]["enabled"]
        assert config["retrieval"]["dense_store"] == "qdrant"
        called.append(config["id"])
        return Retriever()

    def generate(prompt, config, seed=None):
        assert "PENANDA_EVIDENCE" in prompt
        response = build_fallback_response(reason="fixture", config_id="B2")
        return Generation(json.dumps(response), 50, 20, 1)

    monkeypatch.setattr(pipeline, "_retriever_for_config", retriever_for_config)
    monkeypatch.setattr(pipeline, "generate", generate)
    trace = tmp_path / "trace.jsonl"
    result = api.predict("Jam buka?", "2026-12-01", config_id="B2", trace_log_path=trace)
    assert called == ["B2"]
    assert result["meta"]["fallback"] is False
    assert json.loads(trace.read_text())["prompt_tokens"] == 50
    assert "pipeline_ms" in json.loads(trace.read_text())["stages_ms"]


def test_predict_adaptive_delegates_config_to_pipeline(tmp_path, monkeypatch):
    from wikiwisata.experiments import adaptive, pipeline
    from wikiwisata.serving import api

    sentinel = object()
    monkeypatch.setattr(pipeline, "_retriever_for_config", lambda config: sentinel)
    called = []
    def run_item(item, config, retriever, seed, config_id, prompt_id, prompt_version, repair):
        assert retriever is sentinel
        assert config["planner"]["enabled"] and config["verification"]["enabled"]
        called.append(item["question"])
        return {"id": item["id"], "slice": item["slice"], "answerable": None,
                "parse_error": None, "output": build_fallback_response(reason="fixture", config_id=config_id),
                "prompt_tokens": 2, "output_tokens": 3, "latency_ms": 1,
                "retrieved_passage_ids": [], "normalized": []}

    monkeypatch.setattr(adaptive, "run_item", run_item)
    response = api.predict("Jam buka?", "2026-12-01", config_id="B4", trace_log_path=tmp_path / "trace")
    assert called == ["Jam buka?"]
    assert response["meta"]["fallback"] is False


def test_predict_rejects_impossible_calendar_date_without_loading_model(tmp_path, monkeypatch):
    from wikiwisata.serving import api

    monkeypatch.setattr(api, "load_config", lambda *a: (_ for _ in ()).throw(AssertionError("model/config dipanggil")))
    result = api.predict("Jam buka?", "2026-02-30", config_id="B4", trace_log_path=tmp_path / "trace")
    assert result["meta"]["fallback"] is True
    assert json.loads((tmp_path / "trace").read_text())["fallback_reason"] == "invalid_travel_date"


def test_predict_pipeline_parse_error_is_traced_as_fallback(tmp_path, monkeypatch):
    from wikiwisata.experiments import pipeline
    from wikiwisata.serving import api

    monkeypatch.setattr(pipeline, "_retriever_for_config", lambda *a: None)
    monkeypatch.setattr(pipeline, "run_items", lambda *a, **k: {"items": [
        {"parse_error": "truncated JSON", "output": None, "prompt_tokens": 10, "output_tokens": 5}]})
    result = api.predict("Jam buka?", "2026-12-01", config_id="B2", trace_log_path=tmp_path / "trace")
    assert result["meta"]["fallback"] is True
    trace = json.loads((tmp_path / "trace").read_text())
    assert trace["fallback_reason"] == "inference_or_parse_error"
    assert "truncated JSON" in trace["error"]
    assert trace["prompt_tokens"] == 10



def test_serving_serializes_inference_but_not_guardrail(tmp_path, monkeypatch):
    from wikiwisata.experiments import pipeline
    from wikiwisata.serving import api

    first_started = Event()
    release_first = Event()
    second_waiting = Event()
    calls = []
    original_start = api.RequestTracer.start_stage

    def start_stage(tracer):
        if tracer.question == "Pertanyaan kedua":
            second_waiting.set()
        return original_start(tracer)

    def run_items(config, items, seed, **kwargs):
        question = items[0]["question"]
        calls.append(question)
        if question == "Pertanyaan pertama":
            first_started.set()
            assert release_first.wait(10)
        return {"items": [{
            "parse_error": None, "output": build_fallback_response(reason="fixture", config_id="B0"),
            "prompt_tokens": 3, "output_tokens": 2,
        }]}

    monkeypatch.setattr(api.RequestTracer, "start_stage", start_stage)
    monkeypatch.setattr(pipeline, "_retriever_for_config", lambda config: None)
    monkeypatch.setattr(pipeline, "run_items", run_items)
    trace_path = tmp_path / "trace.jsonl"

    with ThreadPoolExecutor(max_workers=3) as executor:
        def submit(question, travel_date="2026-12-13"):
            return executor.submit(api.predict, question, travel_date, "B0", trace_log_path=trace_path)

        first = submit("Pertanyaan pertama")
        try:
            assert first_started.wait(10)
            second = submit("Pertanyaan kedua")
            assert second_waiting.wait(10)
            guardrail = submit("Tanggal invalid", "2026-02-30").result(timeout=5)
            assert guardrail["meta"]["fallback"] is True
            assert calls == ["Pertanyaan pertama"]
        finally:
            release_first.set()
        assert first.result(timeout=5)["meta"]["fallback"] is False
        assert second.result(timeout=5)["meta"]["fallback"] is False

    traces = {row["question"]: row for row in map(json.loads, trace_path.read_text().splitlines())}
    assert traces["Tanggal invalid"]["stages_ms"] == {}
    assert calls == ["Pertanyaan pertama", "Pertanyaan kedua"]
    assert traces["Pertanyaan kedua"]["stages_ms"]["queue_ms"] > 0
    assert traces["Pertanyaan kedua"]["stages_ms"]["pipeline_ms"] >= 0



def test_serving_queue_timeout_returns_traced_fallback(tmp_path, monkeypatch):
    from wikiwisata.experiments import pipeline
    from wikiwisata.serving import api

    monkeypatch.setattr(api, "load_api_config", lambda: {"timeout_seconds": 0.01})

    def forbidden(*args, **kwargs):
        raise AssertionError("pipeline called after queue timeout")

    monkeypatch.setattr(pipeline, "_retriever_for_config", forbidden)
    trace = tmp_path / "timeout.jsonl"
    with api._INFERENCE_LOCK:
        result = api.predict("Jam buka?", "2026-12-01", "B0", trace_log_path=trace)
        assert api._INFERENCE_LOCK.locked()

    validate(result, SCHEMA_PATH)
    assert result["meta"]["fallback"]
    record = json.loads(trace.read_text())
    assert record["request_id"] == result["meta"]["request_id"]
    assert record["fallback_reason"] == "inference_queue_timeout"
    assert set(record["stages_ms"]) == {"queue_ms"}


def test_predict_verifier_failure_hides_unverified_answer_and_records_cause(tmp_path, monkeypatch):
    from wikiwisata.experiments import pipeline
    from wikiwisata.serving import api

    monkeypatch.setattr(pipeline, "_retriever_for_config", lambda *_: None)
    parsed = build_fallback_response(reason="Verifikasi klaim gagal.", config_id="B4")
    parsed["answer"] = "Teks dari model sebelum verifikasi"
    monkeypatch.setattr(pipeline, "run_items", lambda *a, **k: {"items": [{
        "parse_error": None, "output": parsed, "prompt_tokens": 100, "output_tokens": 60,
        "claim_verification": {"status": "verification_failed"},
    }]})
    path = tmp_path / "trace.jsonl"
    response = api.predict("Jam buka?", "2026-12-16", config_id="B4", trace_log_path=path)
    assert response["verdict"] == "abstain"
    assert response["meta"]["claim_verification"] == {"status": "verification_failed"}
    assert parsed["answer"] not in response["answer"]
    assert response["claims"] == response["citations"] == []
    record = json.loads(path.read_text())
    assert record["fallback_reason"] == "verification_failed"
    assert record["output_tokens"] == 60


def test_web_cache_reuses_answer_with_fresh_metadata_and_skips_b4(tmp_path, monkeypatch):
    from collections import OrderedDict

    from wikiwisata.experiments import pipeline
    from wikiwisata.serving import api

    calls = []
    clock = [1.0]

    def run_items(config, items, seed, **kwargs):
        config_id = config["id"]
        date = items[0]["travel_date"]
        calls.append((config_id, date))
        if config_id == "B2":
            assert config["retrieval"]["use_cache"] is False
        output = build_fallback_response(reason="fixture", config_id=config_id)
        output.update(answer="Keraton Yogyakarta berada di Kota Yogyakarta.", verdict="answered", abstain_reason=None)
        return {"items": [{"parse_error": None, "output": output, "prompt_tokens": 30, "output_tokens": 9}]}

    monkeypatch.setattr(api, "_WEB_ANSWER_CACHE", OrderedDict())
    monkeypatch.setattr(api, "monotonic", lambda: clock[0])
    monkeypatch.setattr(api, "load_api_config", lambda: {"timeout_seconds": 0.01})
    monkeypatch.setattr(pipeline, "_retriever_for_config", lambda config: None)
    monkeypatch.setattr(pipeline, "run_items", run_items)
    trace_path = tmp_path / "web-cache.jsonl"

    def request(config_id, date="2026-12-01"):
        return api.predict("Di mana Keraton Yogyakarta?", date, config_id, source="ui", trace_log_path=trace_path)

    first = request("B2")
    original_answer = first["answer"]
    first["answer"] = "Mutasi pada hasil pemanggil"
    with api._INFERENCE_LOCK:
        repeated = request("B2")
    assert repeated["answer"] == original_answer
    assert repeated["meta"]["request_id"] != first["meta"]["request_id"]
    assert repeated["meta"]["cache_hit"] is True
    assert calls == [("B2", "2026-12-01")]

    request("B2", "2026-12-15")
    request("B0")
    clock[0] += api._WEB_ANSWER_CACHE_SECONDS
    assert not request("B2")["meta"].get("cache_hit")
    assert not request("B4")["meta"].get("cache_hit")
    assert not request("B4")["meta"].get("cache_hit")
    assert calls == [
        ("B2", "2026-12-01"), ("B2", "2026-12-15"), ("B0", "2026-12-01"),
        ("B2", "2026-12-01"), ("B4", "2026-12-01"), ("B4", "2026-12-01"),
    ]
    traces = list(map(json.loads, trace_path.read_text().splitlines()))
    assert set(traces[1]["stages_ms"]) == {"answer_cache_hit_ms"}
    assert traces[1]["prompt_tokens"] == traces[1]["output_tokens"] == 0


def test_web_b6_reuses_reranking_only_inside_one_request(tmp_path, monkeypatch):
    from collections import OrderedDict

    from wikiwisata.experiments import pipeline
    from wikiwisata.serving import api

    class Retriever:
        reranker_calls = 0

        def search(self, query, **options):
            assert options["rerank"]
            self.reranker_calls += 1
            return [{"passage_id": query}]

    real_retriever = Retriever()
    tool = {"tool": "search_places", "arguments": {}, "status": "ok", "result": {"count": 0}}

    def run_items(config, items, seed, *, retriever, **kwargs):
        original = retriever.search("tempat", rerank=True, k=5)
        assert retriever.search("tempat", k=5, rerank=True) == original
        assert retriever.search("lokasi", rerank=True, k=5) != original
        output = build_fallback_response(reason="fixture", config_id=config["id"])
        output.update(answer="Tempat ditemukan dari passage.", verdict="answered", abstain_reason=None)
        return {"items": [{
            "parse_error": None, "output": output, "prompt_tokens": 30, "output_tokens": 9, "tool_calls": [tool],
        }]}

    monkeypatch.setattr(api, "_WEB_ANSWER_CACHE", OrderedDict())
    monkeypatch.setattr(pipeline, "_retriever_for_config", lambda config: real_retriever)
    monkeypatch.setattr(pipeline, "run_items", run_items)
    for _ in range(2):
        response = api.predict(
            "Cari tempat wisata.", "2026-12-01", "B6", source="ui", trace_log_path=tmp_path / "tools.jsonl",
        )
        assert not response["meta"]["fallback"]
        assert not response["meta"].get("cache_hit")
    assert real_retriever.reranker_calls == 4


def test_optimize_historical_serving_config_trims_budget_and_planner() -> None:
    from wikiwisata.serving.api import _optimize_historical_serving_config

    base = {
        "retrieval": {"enabled": True, "top_k": 5, "backend": "hybrid_rerank"},
        "budget": {"truncate_context": False, "max_context_tokens": 4096},
        "decoding": {"temperature": 0.2, "max_new_tokens": 512},
        "verification": {"enabled": True, "max_retries": 1},
        "planner": {"enabled": True},
    }
    simple = _optimize_historical_serving_config(json.loads(json.dumps(base)), "Di mana Keraton Yogyakarta?")
    assert simple["retrieval"]["top_k"] == 2
    assert simple["retrieval"]["backend"] == "hybrid"
    assert simple["budget"]["max_context_tokens"] == 600
    assert simple["decoding"]["temperature"] == 0.0
    assert simple["decoding"]["max_new_tokens"] == 150
    assert simple["verification"]["skip_evidence_check"] is True
    assert simple["verification"]["fast_deterministic_only"] is True
    assert simple["planner"]["enabled"] is False

    multi = _optimize_historical_serving_config(
        json.loads(json.dumps(base)),
        "Jam buka Keraton Yogyakarta dan harga tiket masuknya berapa?",
    )
    assert multi["planner"]["enabled"] is True


def test_warmup_serving_uses_historical_when_local_model_missing(tmp_path, monkeypatch) -> None:
    from wikiwisata.experiments import generate as gen_mod
    from wikiwisata.experiments import pipeline as pipe_mod
    from wikiwisata.serving import api

    loaded_models = []
    searches = []

    class DummyRetriever:
        def search(self, query, **kwargs):
            searches.append((query, kwargs))
            return []

    monkeypatch.setattr(
        api,
        "load_config",
        lambda path: {
            "id": "B4",
            "model": {"local_path": str(tmp_path / "missing_model")},
        },
    )
    monkeypatch.setattr(pipe_mod, "_retriever_for_config", lambda cfg: DummyRetriever())
    monkeypatch.setattr(gen_mod, "load_model", lambda cfg: loaded_models.append(cfg["id"]))

    api.warmup_serving("B4")
    assert len(searches) == 1
    assert loaded_models == ["B4"]
