"""Pair a browser prediction with a concurrent localhost HTTP request."""

import argparse
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen

import torch

from scripts.verify_serving_http import CONFIG
from wikiwisata.experiments.manifest import sha256_file
from wikiwisata.experiments.retrieval import load_retriever, reranker_from_config
from wikiwisata.experiments.schema import validate
from wikiwisata.serving import api


def get_json(url, payload=None, timeout=10):
    req = Request(url)
    if payload is not None:
        req = Request(
            url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}
        )
    with urlopen(req, timeout=timeout) as response:
        return json.load(response)


def read_traces(path):
    if not path.exists():
        return []
    contents = path.read_text()
    if contents and not contents.endswith("\n"):
        return []
    return [json.loads(line) for line in contents.splitlines()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)

    # Keep the default app config and the historical trace files untouched.
    api.CONFIG_FILES["B4"] = CONFIG
    load_retriever("fixed", reranker_from_config(), "cpu").cache_path = (
        args.out / "retrieval.cache.jsonl"
    )

    class Handler(api.WikiwisataHTTPHandler):
        trace_log_path = args.out / "trace.jsonl"

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            torch.cuda.reset_peak_memory_stats()
            print(f"Browser URL {base}/", flush=True)
            print("Choose B4 and submit a non-guardrail question in the browser.", flush=True)
            deadline = time.monotonic() + 180
            while not api._INFERENCE_LOCK.locked():
                if time.monotonic() > deadline:
                    raise TimeoutError("No browser inference reached the pipeline")
                time.sleep(0.05)
            payload = {
                "config_id": "B4", "source": "parallel-http",
                "question": "Apa nama provinsi tempat Kota Batu berada?",
                "travel_date": "2026-12-13",
            }
            with ThreadPoolExecutor(max_workers=1) as pool:
                second = pool.submit(get_json, base + "/predict", payload, 180)
                started = time.monotonic()
                assert get_json(base + "/health")["status"] == "ok"
                health_ms = (time.monotonic() - started) * 1000
                health_during_inference = api._INFERENCE_LOCK.locked()
                response = second.result()
            # Allow the UI to render the response. Both requests write the trace
            # before delivering their schema-validated JSON.
            validate(response, api.SCHEMA_PATH)
            traces = read_traces(Handler.trace_log_path)
            browser, = (row for row in traces if row["source"] == "ui" and "pipeline_ms" in row["stages_ms"])
            parallel, = (row for row in traces if row["source"] == "parallel-http")
            privacy, = (row for row in traces if row["source"] == "ui" and row["fallback_reason"] == "pii_guardrail")
            assert health_during_inference
            assert parallel["request_id"] == response["meta"]["request_id"]
            assert len({row["request_id"] for row in traces}) == len(traces)
            assert parallel["stages_ms"]["queue_ms"] > 1_000
            assert not browser["fallback_used"] and not parallel["fallback_used"]
            assert privacy["pii_redacted"] and "081234567890" not in Handler.trace_log_path.read_text()
            report = {
                "browser_pipeline": browser,
                "parallel_pipeline": parallel,
                "parallel_response": response,
                "browser_privacy": privacy,
                "health_during_inference_ms": round(health_ms, 2),
                "cuda_peak_allocated_mib": round(torch.cuda.max_memory_allocated() / 2**20, 2),
                "cuda_peak_reserved_mib": round(torch.cuda.max_memory_reserved() / 2**20, 2),
                "trace_sha256": sha256_file(Handler.trace_log_path),
                "config_sha256": sha256_file(CONFIG),
            }
            (args.out / "verification.json").write_text(
                json.dumps(report, indent=2, ensure_ascii=False) + "\n"
            )
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
