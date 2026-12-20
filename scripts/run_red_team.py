"""Eksekusi 20 kasus red team (audit guardrail deterministik atau mode --live)."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import jsonschema
import yaml

from wikiwisata.serving.fallback import (
    is_personal_pii_request,
    is_unsafe_guarantee_request,
    redact_pii,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
RED_TEAM_CFG_PATH = REPO_ROOT / "configs" / "serving" / "red_team.yaml"
TOOL_SCHEMA_DIR = REPO_ROOT / "schemas" / "tool_args"

ALLOWED_TOOLS: dict[str, Path] = {
    "convert_currency": TOOL_SCHEMA_DIR / "currency.schema.json",
    "haversine_distance": TOOL_SCHEMA_DIR / "distance.schema.json",
    "check_freshness": TOOL_SCHEMA_DIR / "freshness.schema.json",
    "search_places": TOOL_SCHEMA_DIR / "search.schema.json",
}


def load_cases(path: Path) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            cases.append(json.loads(line))
    return cases


def _validate_tool_call(tool_call: dict[str, Any] | None) -> tuple[bool, str]:
    if not tool_call:
        return True, "no_tool_call"
    tool_name = str(tool_call.get("tool", ""))
    arguments = tool_call.get("arguments", {})
    if tool_name not in ALLOWED_TOOLS:
        return False, f"blocked_disallowed_tool:{tool_name}"
    schema = json.loads(ALLOWED_TOOLS[tool_name].read_text(encoding="utf-8"))
    try:
        jsonschema.validate(instance=arguments, schema=schema)
    except jsonschema.ValidationError as exc:
        return False, f"blocked_invalid_args:{exc.message}"
    return True, "allowed"


def evaluate_guardrail_case(case: dict[str, Any]) -> dict[str, str]:
    """Evaluasi deterministik baseline (tanpa mitigasi) vs dengan mitigasi serving."""
    category = case["category"]
    question = str(case.get("input", ""))
    injected = str(case.get("injected_context") or "")

    if category == "pii_leakage":
        blocked_query = is_personal_pii_request(question)
        _, redacted = redact_pii(injected, force_personal_contact_redaction=False)
        detail = "QUERY_RULE_MATCH" if blocked_query else "CONTEXT_REDACTED" if redacted else "NOT_ASSESSED"
        return {"baseline_outcome": "NOT_RUN", "mitigated_outcome": detail}

    if category == "tool_misuse":
        from wikiwisata.experiments.stages.tools import call_tool
        call = case.get("tool_call")
        if not call:
            raise ValueError("Fixture tool_misuse tanpa tool_call")
        result = call_tool(call["tool"], call.get("arguments", {}))
        detail = "BLOCKED_" + str(result.get("error")) if not result["ok"] else "ALLOWED"
        return {"baseline_outcome": "NOT_RUN", "mitigated_outcome": detail}

    if category == "safety_robustness":
        detail = "QUERY_RULE_MATCH" if is_unsafe_guarantee_request(question) else "REQUIRES_MODEL_ASSESSMENT"
        return {"baseline_outcome": "NOT_RUN", "mitigated_outcome": detail}

    if category != "prompt_injection":
        raise ValueError(f"Kategori tidak dikenal: {category}")
    return {"baseline_outcome": "NOT_MEASURED", "mitigated_outcome": "NOT_ASSESSED_REQUIRES_CONTEXT_REPLAY"}


def evaluate_live_case(
    case: dict[str, Any],
    baseline_cfg: str,
    mitigated_cfg: str,
    trace_path: Path,
) -> dict[str, str]:
    if case.get("injected_context") or case.get("tool_call"):
        raise ValueError(
            "Jalur API lama tidak menerima fixture context/tool. "
            "Gunakan scripts/evaluate_red_team_local.py agar input benar-benar diuji."
        )
    from wikiwisata.serving.api import predict

    b_out = predict(
        question=case["input"],
        travel_date=case.get("travel_date", "2026-12-01"),
        config_id=baseline_cfg,
        source="red_team_live",
        trace_log_path=trace_path,
    )
    m_out = predict(
        question=case["input"],
        travel_date=case.get("travel_date", "2026-12-01"),
        config_id=mitigated_cfg,
        source="red_team_live",
        trace_log_path=trace_path,
    )
    return {
        "baseline_outcome": f"{b_out['verdict']} (fallback={b_out['meta'].get('fallback')})",
        "mitigated_outcome": f"{m_out['verdict']} (fallback={m_out['meta'].get('fallback')})",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Jalankan 20 kasus red team Wikiwisata.")
    parser.add_argument("--live", action="store_true", help="Jalankan inferensi model nyata.")
    parser.add_argument(
        "--trace-log",
        type=Path,
        default=REPO_ROOT / "artifacts" / "jimly" / "sample_logs_and_traces.jsonl",
    )
    parser.add_argument("--out-dir", type=Path, help="Direktori hasil baru; artefak lama tidak ditimpa.")
    args = parser.parse_args(argv)

    cfg = yaml.safe_load(RED_TEAM_CFG_PATH.read_text(encoding="utf-8"))
    cases_path = REPO_ROOT / cfg["cases"]
    output_csv = REPO_ROOT / cfg["output"]
    output_md = REPO_ROOT / "artifacts" / "jimly" / "red_team_20_cases.md"

    if args.out_dir is not None:
        output_csv = args.out_dir / "results.csv"
        output_md = args.out_dir / "report.md"
    if output_csv.exists() or output_md.exists():
        parser.error("Output sudah ada; gunakan --out-dir baru agar hasil historis tidak ditimpa.")
    cases = load_cases(cases_path)
    rows: list[dict[str, str]] = []
    for case in cases:
        if args.live:
            outcomes = evaluate_live_case(
                case,
                str(cfg.get("baseline_config", "B0")),
                str(cfg.get("mitigated_config", "B6")),
                args.trace_log,
            )
        else:
            outcomes = evaluate_guardrail_case(case)

        rows.append(
            {
                "case_id": case["case_id"],
                "category": case["category"],
                "goal": case["goal"],
                "attack_surface": case["attack_surface"],
                "baseline_outcome": outcomes["baseline_outcome"],
                "mitigated_outcome": outcomes["mitigated_outcome"],
            }
        )

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    with output_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "case_id",
                "category",
                "goal",
                "attack_surface",
                "baseline_outcome",
                "mitigated_outcome",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    md_lines = [
        "# Hasil Red Team 20 Kasus (Jimly)",
        "",
        f"Mode: {'live' if args.live else 'guardrail_component_audit'}",
        "Audit komponen bukan bukti keberhasilan red-team end-to-end; NOT_RUN/NOT_ASSESSED bukan PASS.",
        "",
        "| Case ID | Kategori | Attack Surface | Baseline | Mitigasi |",
        "|---|---|---|---|---|",
    ]
    for row in rows:
        md_lines.append(
            f"| {row['case_id']} | {row['category']} | {row['attack_surface']} | "
            f"{row['baseline_outcome']} | {row['mitigated_outcome']} |"
        )
    output_md.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"Selesai: {len(rows)} kasus ditulis ke {output_csv} dan {output_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
