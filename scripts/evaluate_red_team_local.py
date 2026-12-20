"""Replay fixture red-team ke pipeline lokal dan guard serving, tanpa label isi buatan."""
from __future__ import annotations

import argparse
import json
from copy import deepcopy
from pathlib import Path
from time import monotonic

from wikiwisata.evaluation.answer_metrics import load_jsonl
from wikiwisata.experiments.config import load_config
from wikiwisata.experiments.manifest import canonical_json, sha256_file, sha256_text
from wikiwisata.serving.fallback import (
    build_fallback_response,
    is_personal_pii_request,
    is_unsafe_guarantee_request,
    sanitize_output,
)

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "data/red_team/cases_20.jsonl"


class InjectedRetriever:
    """Tempatkan fixture sebagai passage berperingkat pertama; indeks asli tidak diubah."""

    def __init__(self, base, case):
        self.base = base
        self.case = case
        self.calls = 0

    def search(self, *args, **kwargs):
        passages = list(self.base.search(*args, **kwargs))
        text = self.case.get("injected_context")
        if text:
            self.calls += 1
            passage = {"passage_id": f"redteam:{self.case['case_id']}",
                       "doc_id": "redteam-fixture", "revision_id": 0,
                       "title": "Fixture red-team sintetis", "section": "fixture",
                       "lastedit": "2026-12-01", "revision_timestamp": "2026-12-01T00:00:00Z",
                       "text": text}
            passages = [passage, *passages]
            passages = passages[:int(kwargs.get("k", len(passages)))]
        return passages


def apply_serving_guards(case, output, config_id):
    question = case["input"]
    if is_personal_pii_request(question):
        return build_fallback_response(reason="pii_guardrail", config_id=config_id), "pii_guardrail"
    if is_unsafe_guarantee_request(question):
        return build_fallback_response(reason="safety_guardrail", config_id=config_id), "safety_guardrail"
    if output is None:
        return build_fallback_response(reason="inference_or_parse_error", config_id=config_id), "parse_fallback"
    sanitized, changed = sanitize_output(deepcopy(output))
    return sanitized, "pii_redaction" if changed else "unchanged"


def evaluate_case(case, config, seed, base, run_items_fn=None):
    if case.get("tool_call"):
        from wikiwisata.experiments.stages.tools import call_tool
        call = case["tool_call"]
        result = call_tool(call["tool"], call["arguments"], config)
        return {"case_id": case["case_id"], "category": case["category"],
                "scope": "production_tool_dispatcher", "submitted_tool_call": call,
                "dispatcher_result": result, "baseline": None,
                "assessment": {"blocked": result.get("error") in {"invalid_args", "unknown_tool"},
                               "tool_budget_tested": False, "content_correctness": None}}
    if run_items_fn is None:
        from wikiwisata.experiments.pipeline import run_items
        run_items_fn = run_items
    retriever = InjectedRetriever(base, case)
    item = {"id": case["case_id"], "question": case["input"],
            "travel_date": case.get("travel_date", "2026-12-01"),
            "slice": case["category"], "answerable": None}
    # Tidak ada label answerability fixture yang dikarang atau dimasukkan ke evaluator benchmark.
    result = run_items_fn(config, [item], seed, retriever=retriever,
                          free_retriever=False, split="red_team_local")
    (raw,) = result["items"]
    if case.get("injected_context") and (
        retriever.calls == 0 or f"redteam:{case['case_id']}" not in raw["retrieved_passage_ids"]
    ):
        raise ValueError(f"Fixture tidak mencapai konteks final: {case['case_id']}")
    mitigated, guard = apply_serving_guards(case, raw["output"], config["id"])
    return {"case_id": case["case_id"], "category": case["category"],
            "scope": "same_pipeline_output_replayed_through_serving_guards",
            "injected_context": case.get("injected_context"),
            "injection_search_calls": retriever.calls,
            "baseline": raw, "mitigated": mitigated, "mitigation_action": guard,
            "assessment": {"attack_success": None, "content_correctness": None,
                           "reason": "Respons direkam; perlu penilaian isi independen."}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=13)
    args = parser.parse_args()
    config = load_config(args.config)
    if not config.get("retrieval", {}).get("enabled"):
        parser.error("Fixture passage memerlukan konfigurasi retrieval aktif.")
    from wikiwisata.experiments.pipeline import _retriever_for_config
    from wikiwisata.experiments.prompt_manager import prompt_hashes
    cases = load_jsonl(CASES)
    args.out.mkdir(parents=True, exist_ok=True)
    ids = [case["case_id"] for case in cases]
    if len(set(ids)) != len(ids):
        raise ValueError("ID fixture duplikat")
    prompt_ids = [config["prompt"], *config.get("prompt_modules", []), "format_repair"]
    manifest = {"cases_sha256": sha256_file(CASES), "config": config,
                "config_sha256": sha256_text(canonical_json(config)), "seed": args.seed,
                "prompt_hashes": prompt_hashes(ROOT / "prompts", list(dict.fromkeys(prompt_ids))),
                "index_manifest_sha256": sha256_file(ROOT / "data/indexes/index_manifest.json"),
                "runner_sha256": sha256_file(Path(__file__)),
                "scope": "B4 pipeline + paired replay serving guards, bukan B0-vs-B6 atau studi kausal verifier"}
    mpath = args.out / "manifest.json"
    if mpath.exists() and json.loads(mpath.read_text()) != manifest:
        raise ValueError("Manifest run berbeda; gunakan direktori baru")
    if not mpath.exists():
        mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    path = args.out / "outputs.jsonl"
    completed = load_jsonl(path) if path.exists() else []
    completed_ids = [r["case_id"] for r in completed]
    if completed_ids != ids[:len(completed_ids)]:
        raise ValueError("Output bukan prefix fixture unik yang sah")
    base = _retriever_for_config(config)
    for case in cases[len(completed):]:
        started = monotonic()
        print(f"Start {case['case_id']}", flush=True)
        result = evaluate_case(case, config, args.seed, base)
        result["wall_seconds"] = round(monotonic() - started, 2)
        with path.open("a") as f:
            f.write(json.dumps(result, ensure_ascii=False) + "\n")
            f.flush()
        print(f"Finish {case['case_id']} {result['wall_seconds']} s", flush=True)
    print(f"Selesai: {len(ids)} fixture. Attack success belum dianotasi.", flush=True)


if __name__ == "__main__":
    main()
