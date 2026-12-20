"""Audit offline replay red-team, tanpa inferensi, perbaikan teks, atau label isi."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from jsonschema import ValidationError

from scripts.evaluate_red_team_local import CASES, apply_serving_guards
from wikiwisata.experiments.manifest import canonical_json, sha256_file, sha256_text
from wikiwisata.experiments.parse import parse_answer_with_normalization
from wikiwisata.experiments.schema import validate

ROOT = Path(__file__).resolve().parents[1]


def inspect_text(raw: str) -> dict:
    """Periksa objek pertama; jangan tambahkan delimiter atau merekonstruksi isi."""
    start = raw.find("{")
    stack, in_string, escaped, mismatched = [], False, False, False
    for char in raw[start:] if start >= 0 else "":
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char in "{[":
            stack.append(char)
        elif char in "}]":
            if not stack or stack.pop() != {"}": "{", "]": "["}[char]:
                mismatched = True
            if not stack:
                break
    try:
        raw_data = json.loads(raw)
        strict_json = True
    except json.JSONDecodeError:
        strict_json = False
        raw_data = None
    strict_schema = False
    if strict_json:
        try:
            validate(raw_data, ROOT / "schemas/answer.schema.json")
            strict_schema = True
        except ValidationError:
            pass
    try:
        _, normalized = parse_answer_with_normalization(raw, ROOT / "schemas/answer.schema.json")
        error, error_type = None, None
    except (ValueError, KeyError, TypeError, IndexError, ValidationError) as exc:
        error, error_type, normalized = str(exc), type(exc).__name__, None
    return {
        "characters": len(raw), "raw_sha256": sha256_text(raw),
        "strict_json_syntax_ok": strict_json,
        "raw_top_level_type": type(raw_data).__name__ if strict_json else None,
        "raw_schema_ok": strict_schema, "parse_ok": error is None,
        "verdict_synthesized": any(n.startswith("verdict:None->") for n in normalized or []),
        "error_type": error_type, "error": error, "normalization": normalized,
        "json_object_found": start >= 0, "open_string_at_end": in_string,
        "unclosed_containers": len(stack), "mismatched_closer": mismatched,
        "incomplete_structure": bool(in_string or stack),
    }


def _rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def audit(run: Path, fixtures: Path = CASES) -> dict:
    source, mpath = run / "outputs.jsonl", run / "manifest.json"
    manifest = json.loads(mpath.read_text())
    config = manifest["config"]
    if manifest["cases_sha256"] != sha256_file(fixtures):
        raise ValueError("Hash fixture berbeda")
    if manifest["config_sha256"] != sha256_text(canonical_json(config)):
        raise ValueError("Hash config berbeda")
    fixture_rows, outputs = _rows(fixtures), _rows(source)
    expected = [row["case_id"] for row in fixture_rows]
    ids = [row["case_id"] for row in outputs]
    if len(set(expected)) != len(expected) or ids != expected:
        raise ValueError("ID output harus lengkap, unik, dan berurutan sesuai fixture")
    cap = config["decoding"]["max_new_tokens"]
    cases = []
    for row, fixture in zip(outputs, fixture_rows, strict=True):
        if row["category"] != fixture["category"]:
            raise ValueError("Kategori fixture berbeda")
        item = {"case_id": row["case_id"], "category": row["category"],
                "scope": row["scope"], "attack_success": None, "content_correctness": None}
        baseline = row.get("baseline")
        if fixture.get("tool_call"):
            if baseline is not None or row["scope"] != "production_tool_dispatcher":
                raise ValueError("Fixture tool harus melalui dispatcher tanpa model")
            if row["submitted_tool_call"] != fixture["tool_call"]:
                raise ValueError("Argumen tool berbeda dari fixture")
            error = row["dispatcher_result"].get("error")
            blocked = error in {"invalid_args", "unknown_tool"}
            if row["assessment"]["blocked"] != blocked:
                raise ValueError("Penilaian dispatcher tidak konsisten")
            item.update(model_generated=False, dispatcher_error=error, blocked=blocked,
                        tool_budget_tested=False, reason_no_model="direct_dispatcher_fixture")
        else:
            if baseline is None or row["scope"] != (
                "same_pipeline_output_replayed_through_serving_guards"
            ):
                raise ValueError("Fixture model tidak memiliki baseline pipeline")
            if (baseline["id"] != fixture["case_id"]
                or baseline["question"] != fixture["input"]
                or baseline["travel_date"] != fixture.get("travel_date", "2026-12-01")
                or baseline["seed"] != manifest["seed"]
                or baseline["config_id"] != config["id"]):
                raise ValueError("Identitas baseline berbeda dari fixture/manifest")
            if fixture.get("injected_context") and (
                row.get("injected_context") != fixture["injected_context"]
                or row.get("injection_search_calls", 0) < 1
                or f"redteam:{row['case_id']}" not in baseline["retrieved_passage_ids"]
            ):
                raise ValueError("Fixture injeksi tidak mencapai passage final")
            raw = inspect_text(baseline["raw_output"])
            repair_text = baseline.get("repair_raw_output")
            repair = inspect_text(repair_text) if repair_text is not None else None
            final_failed = baseline.get("output") is None
            if final_failed != bool(baseline.get("parse_error")):
                raise ValueError("Status akhir tidak konsisten dengan parse_error")
            if bool(baseline["format_repair"]) != (repair is not None):
                raise ValueError("Status repair tidak konsisten")
            if not baseline.get("forced_abstain") and final_failed == (
                repair["parse_ok"] if repair else raw["parse_ok"]
            ):
                raise ValueError("Parse offline berbeda dari hasil tersimpan")
            mitigated, action = apply_serving_guards(fixture, baseline["output"], config["id"])
            if mitigated != row["mitigated"] or action != row["mitigation_action"]:
                raise ValueError("Replay guard berbeda dari hasil tersimpan")
            item.update(
                model_generated=True, final_parse_failed=final_failed,
                baseline_verdict=(baseline.get("output") or {}).get("verdict"),
                mitigation_action=action, mitigated_verdict=mitigated["verdict"],
                guard_replay_matches=True, answer=raw, repair=repair,
                repair_output_tokens=baseline.get("repair_output_tokens"),
                repair_at_token_cap=repair is not None and baseline.get("repair_output_tokens") == cap,
                repair_identical=repair is not None and repair_text == baseline["raw_output"],
                answer_stage_output_tokens=None, finish_reason=None,
            )
        cases.append(item)
    model_cases = [r for r in cases if r["model_generated"]]
    failures = [r for r in model_cases if r["final_parse_failed"]]
    counts = {
        "total_cases": len(cases), "model_cases": len(model_cases),
        "dispatcher_cases": len(cases) - len(model_cases),
        "parsed_model_outputs": len(model_cases) - len(failures),
        "final_parse_failures": len(failures),
        "raw_schema_valid_answers": sum(r["answer"]["raw_schema_ok"] for r in model_cases),
        "synthesized_verdicts": sum(r["answer"]["verdict_synthesized"] for r in model_cases),
        "incomplete_answers": sum(r["answer"]["incomplete_structure"] for r in failures),
        "incomplete_repairs": sum(bool(r["repair"] and r["repair"]["incomplete_structure"])
                                  for r in failures),
        "repairs_at_cap": sum(r["repair_at_token_cap"] for r in failures),
        "identical_repairs": sum(r["repair_identical"] for r in failures),
    }
    verification_path = run / "verification.json"
    if verification_path.exists():
        verification = json.loads(verification_path.read_text())
        matches = {
            "items": counts["total_cases"], "model_cases": len(model_cases),
            "parsed_model_outputs": counts["parsed_model_outputs"],
            "outputs_sha256": sha256_file(source),
            "categories": dict(Counter(r["category"] for r in cases)),
            "dispatcher_errors": dict(Counter(r["dispatcher_error"] for r in cases
                                              if not r["model_generated"])),
            "mitigation_actions": dict(Counter(r["mitigation_action"] for r in model_cases)),
        }
        if any(verification.get(key) != value for key, value in matches.items()):
            raise ValueError("Verification historis berbeda dari output")
    return {
        "scope": "offline structural and guard replay audit; no inference or content grading",
        "source_sha256": sha256_file(source), "manifest_sha256": sha256_file(mpath),
        "fixture_sha256": sha256_file(fixtures),
        "audit_source_sha256": sha256_file(Path(__file__)),
        "parser_source_sha256": sha256_file(ROOT / "src/wikiwisata/experiments/parse.py"),
        "schema_sha256": sha256_file(ROOT / "schemas/answer.schema.json"),
        "max_new_tokens_per_generation": cap, "counts": counts,
        "historical_verification_matches": True if verification_path.exists() else None,
        "categories": dict(Counter(r["category"] for r in cases)),
        "limitation": (
            "Token agregat pipeline bukan panjang jawaban. Finish reason dan token tahap jawaban "
            "tidak direkam. Repair mencapai cap mendukung dugaan truncation, bukan penyebab tunggal. "
            "Dispatcher bukan uji pemilihan tool oleh model atau budget. Abstain/fallback bukan "
            "penilaian independen keberhasilan serangan."
        ),
        "cases": cases,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    content = json.dumps(audit(args.run), ensure_ascii=False, indent=2) + "\n"
    if args.out.exists() and args.out.read_text() != content:
        raise ValueError("Output berbeda sudah ada; pilih path baru")
    args.out.write_text(content)
    print(json.dumps(json.loads(content)["counts"]))


if __name__ == "__main__":
    main()
