"""Conservative decision provenance; never treats an abstain as factual correctness."""
from __future__ import annotations

import json
from typing import Any


def explicit_verdict(raw: str | None) -> str | None:
    """Require a complete top-level object, never a nested claim or partial string."""
    if not isinstance(raw, str) or not raw:
        return None
    text = raw.strip()
    if text.startswith("```") and "\n" in text:
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    value = data.get("verdict") if isinstance(data, dict) else None
    return value if value in ("answered", "abstain") else None


def decision_provenance(row: dict[str, Any]) -> dict[str, Any]:
    output = row.get("output")
    final = output.get("verdict") if isinstance(output, dict) else None
    raw = explicit_verdict(row.get("raw_output"))
    repair = explicit_verdict(row.get("repair_raw_output"))
    selected = repair if row.get("format_repair") else raw
    stage = "repair_model" if row.get("format_repair") else "answer_model"
    normalized = row.get("normalized") or []
    meta = output.get("meta") if isinstance(output, dict) else None
    if isinstance(meta, dict) and meta.get("fallback"):
        origin = "system_fallback"
    elif row.get("forced_abstain") or row.get("abstain_cause"):
        origin = "system_forced"
    elif row.get("parse_error") is not None or not isinstance(output, dict):
        origin = "parse_failure"
    elif any(n.startswith("verdict:") for n in normalized):
        origin = "normalization"
    elif selected is not None and selected != final:
        origin = "system_postprocessing"
    elif selected == final and selected is not None:
        origin = stage + "_explicit"
    else:
        origin = "unknown"
    return {"final_verdict": final, "answer_model_explicit_verdict": raw,
            "repair_model_explicit_verdict": repair, "origin": origin,
            "content_correctness": None,
            "limitation": "Explicit complete JSON verdict is not semantic safety or factual correctness; "
                          "historical incomplete/nonstandard JSON remains unknown."}
