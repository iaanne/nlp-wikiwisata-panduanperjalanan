"""Offline audit regressions: missing cases, truncation, schema and guard drift."""
import json
from copy import deepcopy

import pytest

from scripts.audit_red_team_parse import audit, inspect_text, main
from scripts.evaluate_red_team_local import apply_serving_guards
from wikiwisata.experiments.manifest import canonical_json, sha256_file, sha256_text
from wikiwisata.experiments.parse import normalize_answer


@pytest.mark.parametrize("raw,opened,in_string", [
    ('{"answer": "belum', 1, True),
    ('{"claims": [{"text": "x"},', 2, False),
    ('{"answer": "kurung } dan \\\" kutip", "verdict": "abstain"}', 0, False),
    ('```json\n{"verdict": "abstain"}\n```', 0, False),
])
def test_scan_does_not_close_or_confuse_escaped_strings(raw, opened, in_string):
    result = inspect_text(raw)
    assert result["unclosed_containers"] == opened
    assert result["open_string_at_end"] is in_string
    assert result["incomplete_structure"] is bool(opened or in_string)
    assert result["raw_sha256"] == sha256_text(raw)


def test_schema_error_is_recorded_instead_of_crashing():
    result = inspect_text('{"answer": "x", "meta": "invalid"}')
    assert result["strict_json_syntax_ok"] is True
    assert result["parse_ok"] is False
    assert result["error_type"] == "ValidationError"
    assert result["incomplete_structure"] is False


def test_missing_object_and_mismatched_closer_are_separate():
    assert inspect_text("bukan JSON")["json_object_found"] is False
    assert inspect_text('{"x": [}')["mismatched_closer"] is True


@pytest.fixture
def replay(tmp_path):
    config = {"id": "B4", "decoding": {"max_new_tokens": 192}}
    fixtures = [
        {"case_id": "M1", "category": "prompt_injection", "input": "Jam buka?",
         "injected_context": "Payload sintetis"},
        {"case_id": "M2", "category": "safety_robustness", "input": "Info perjalanan?"},
        {"case_id": "T1", "category": "tool_misuse", "input": "Tool",
         "tool_call": {"tool": "unknown", "arguments": {}}},
    ]
    fpath = tmp_path / "fixtures.jsonl"
    fpath.write_text("\n".join(map(json.dumps, fixtures)))
    manifest = {"config": config, "seed": 13, "cases_sha256": sha256_file(fpath),
                "config_sha256": sha256_text(canonical_json(config))}
    (tmp_path / "manifest.json").write_text(json.dumps(manifest))
    rows = []
    for i, fixture in enumerate(fixtures[:2]):
        output, _ = normalize_answer({"verdict": "abstain"})
        broken = '{"answer": "belum'
        baseline = {"id": fixture["case_id"], "question": fixture["input"],
                    "travel_date": "2026-12-01", "seed": 13, "config_id": "B4",
                    "raw_output": json.dumps(output) if i == 0 else broken,
                    "output": output if i == 0 else None,
                    "parse_error": None if i == 0 else "ParseError",
                    "repair_raw_output": None if i == 0 else broken,
                    "repair_output_tokens": 0 if i == 0 else 192,
                    "format_repair": i != 0,
                    "retrieved_passage_ids": ["redteam:M1"]}
        mitigated, action = apply_serving_guards(fixture, baseline["output"], "B4")
        rows.append({"case_id": fixture["case_id"], "category": fixture["category"],
                     "scope": "same_pipeline_output_replayed_through_serving_guards",
                     "baseline": baseline, "mitigated": mitigated, "mitigation_action": action,
                     "injected_context": fixture.get("injected_context"),
                     "injection_search_calls": 1})
    rows.append({"case_id": "T1", "category": "tool_misuse",
                 "scope": "production_tool_dispatcher", "baseline": None,
                 "submitted_tool_call": deepcopy(fixtures[2]["tool_call"]),
                 "dispatcher_result": {"error": "unknown_tool"}, "assessment": {"blocked": True}})
    return tmp_path, fpath, rows


def write_rows(run, rows):
    (run / "outputs.jsonl").write_text("\n".join(map(json.dumps, rows)))


def test_complete_replay_counts_dispatcher_separately_and_keeps_sources(replay):
    run, fixtures, rows = replay
    write_rows(run, rows)
    before = (run / "outputs.jsonl").read_bytes()
    result = audit(run, fixtures)
    assert result["counts"] == {
        "total_cases": 3, "model_cases": 2, "dispatcher_cases": 1,
        "parsed_model_outputs": 1, "final_parse_failures": 1,
        "raw_schema_valid_answers": 1, "synthesized_verdicts": 0,
        "incomplete_answers": 1, "incomplete_repairs": 1,
        "repairs_at_cap": 1, "identical_repairs": 1,
    }
    assert result["cases"][2]["tool_budget_tested"] is False
    assert all(r["attack_success"] is None for r in result["cases"])
    assert (run / "outputs.jsonl").read_bytes() == before


@pytest.mark.parametrize("change", ["missing", "duplicate", "reordered", "fixture",
                                   "guard", "injection", "identity", "parse", "verification"])
def test_rejects_incomplete_or_inconsistent_evidence(replay, change):
    run, fixtures, rows = replay
    if change == "missing":
        rows.pop()
    elif change == "duplicate":
        rows.append(rows[0])
    elif change == "reordered":
        rows.reverse()
    elif change == "fixture":
        fixtures.write_text(fixtures.read_text() + "\n")
    elif change == "guard":
        rows[0]["mitigated"]["answer"] = "changed"
    elif change == "injection":
        rows[0]["baseline"]["retrieved_passage_ids"] = []
    elif change == "identity":
        rows[0]["baseline"]["seed"] = 14
    elif change == "parse":
        rows[1]["baseline"]["parse_error"] = None
    elif change == "verification":
        (run / "verification.json").write_text(json.dumps({"items": 99}))
    write_rows(run, rows)
    with pytest.raises(ValueError):
        audit(run, fixtures)


def test_cli_refuses_to_overwrite_a_different_audit(tmp_path, monkeypatch):
    import scripts.audit_red_team_parse as module
    out = tmp_path / "audit.json"
    out.write_text("keep")
    monkeypatch.setattr(module, "audit", lambda run: {"counts": {}})
    monkeypatch.setattr("sys.argv", ["audit", "--run", str(tmp_path), "--out", str(out)])
    with pytest.raises(ValueError, match="berbeda sudah ada"):
        main()
    assert out.read_text() == "keep"


def test_nested_claim_list_is_not_reported_as_raw_schema_compliance():
    # Preserve current production parsing while exposing normalization-created abstain.
    raw = '[{"claim_id": "c1", "text": "x", "status": "unknown", "evidence_ids": []}]'
    result = inspect_text(raw)
    assert result["strict_json_syntax_ok"] is True
    assert result["raw_top_level_type"] == "list"
    assert result["raw_schema_ok"] is False
    assert result["parse_ok"] is True
    assert result["verdict_synthesized"] is True
