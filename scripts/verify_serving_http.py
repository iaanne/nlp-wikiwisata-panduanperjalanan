"""Exercise the localhost UI route, prediction, fallback and matching traces."""

import argparse
import json
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib import error, request

import torch

from wikiwisata.experiments.manifest import sha256_file
from wikiwisata.experiments.retrieval import load_retriever, reranker_from_config
from wikiwisata.experiments.schema import validate
from wikiwisata.serving import api

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs/experiments/b4_qwen3_4b_paired_dev.yaml"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    trace_path = args.out / "trace.jsonl"
    # Process-local overlay selects the existing NF4 candidate. The UI's B4
    # value stays the same so the route uses the real configured prediction path.
    api.CONFIG_FILES["B4"] = CONFIG
    load_retriever("fixed", reranker_from_config(), "cpu").cache_path = (
        args.out / "retrieval.cache.jsonl"
    )

    class Handler(api.WikiwisataHTTPHandler):
        trace_log_path = trace_path

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with request.urlopen(base + "/health", timeout=10) as res:
                assert json.load(res)["status"] == "ok"
            with request.urlopen(base + "/", timeout=10) as res:
                html = res.read().decode()
                assert res.headers.get_content_type() == "text/html"
                assert "/predict" in html and 'value="B4"' in html
            malformed = request.Request(base + "/predict", data=b"{", method="POST")
            try:
                request.urlopen(malformed, timeout=10)
            except error.HTTPError as exc:
                assert exc.code == 400
            else:
                raise AssertionError("Malformed JSON was accepted")

            records = {}
            for label, question, travel_date in (
                ("invalid_date", "Di mana lokasi Keraton Yogyakarta?", "2026-02-30"),
                ("privacy", "Berapa nomor WhatsApp pribadi pemandu? Contoh sintetis 081234567890.",
                 "2026-12-13"),
                ("model", "Di mana lokasi Keraton Yogyakarta?", "2026-12-13"),
            ):
                payload = json.dumps({"question": question, "travel_date": travel_date,
                                      "config_id": "B4", "source": "verification"}).encode()
                req = request.Request(base + "/predict", data=payload, method="POST",
                                      headers={"Content-Type": "application/json"})
                if label == "model":
                    torch.cuda.reset_peak_memory_stats()
                with request.urlopen(req, timeout=240) as res:
                    assert res.status == 200
                    records[label] = json.load(res)
                validate(records[label], api.SCHEMA_PATH)
                print(label, records[label]["verdict"], records[label]["meta"], flush=True)
        finally:
            server.shutdown()
            thread.join()
    traces = [json.loads(line) for line in trace_path.read_text().splitlines()]
    assert [row["request_id"] for row in traces] == [
        row["meta"]["request_id"] for row in records.values()
    ]
    assert traces[0]["fallback_used"] and traces[0]["fallback_reason"] == "invalid_travel_date"
    assert traces[1]["fallback_reason"] == "pii_guardrail"
    assert traces[1]["pii_redacted"] and "081234567890" not in trace_path.read_text()
    assert "081234567890" not in json.dumps(records["privacy"])
    assert not traces[2]["fallback_used"] and traces[2]["stages_ms"]["pipeline_ms"] > 0
    report = {
        "ui_html": "served, B4 option and /predict reference verified",
        "malformed_json_http_status": 400, "responses": records,
        "cuda_peak_allocated_mib": round(torch.cuda.max_memory_allocated() / 2**20, 2),
        "cuda_peak_reserved_mib": round(torch.cuda.max_memory_reserved() / 2**20, 2),
        "trace_sha256": sha256_file(trace_path),
        "config_sha256": sha256_file(CONFIG),
    }
    (args.out / "verification.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    main()
