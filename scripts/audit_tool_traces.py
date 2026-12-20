"""Audit mekanis executed tool calls historis tanpa mengeksekusi ulang tool/model."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import jsonschema
import yaml

from wikiwisata.evaluation.answer_metrics import load_jsonl
from wikiwisata.experiments.manifest import sha256_file
from wikiwisata.experiments.stages.tools import SCHEMAS_DIR, TOOL_SCHEMAS

ROOT = Path(__file__).resolve().parents[1]


def audit(run):
    manifest = json.loads((run / "manifest.json").read_text())
    config = yaml.safe_load((run / "config.resolved.yaml").read_text())
    rows = load_jsonl(run / "outputs.jsonl")
    calls = [c for row in rows for c in row.get("tool_calls", [])]
    valid, unknown = 0, 0
    for call in calls:
        name = call["tool"]
        if name not in TOOL_SCHEMAS:
            unknown += 1
            continue
        try:
            jsonschema.validate(call["arguments"], json.loads((SCHEMAS_DIR / TOOL_SCHEMAS[name]).read_text()))
            valid += 1
        except jsonschema.ValidationError:
            pass
    return {
        "run": run.name, "model": manifest["model"], "seed": manifest["seed"], "items": len(rows),
        "calls": len(calls), "items_with_calls": sum(bool(r.get("tool_calls")) for r in rows),
        "max_calls_per_item": max(len(r.get("tool_calls", [])) for r in rows),
        "configured_max_calls": config.get("tools", {}).get("max_calls"),
        "above_pdf_limit_4": sum(len(r.get("tool_calls", [])) > 4 for r in rows),
        "schema_valid_calls": valid, "unknown_tool_names": unknown,
        "recorded_status": dict(Counter(c["status"] for c in calls)),
        "empty_search_results": sum(c["tool"] == "search_places" and isinstance(c.get("result"), dict)
                                    and c["result"].get("count") == 0 for c in calls),
        "tool_content_correctness": None, "unsafe_attempted_calls": None,
        "source_hashes": {str(p.relative_to(ROOT)): sha256_file(p) for p in
                          [run / "outputs.jsonl", run / "manifest.json", run / "config.resolved.yaml"]},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    runs = sorted(p.parent for p in (ROOT / "artifacts/ian/runs").glob("B6*-test-*/outputs.jsonl"))
    rows = [audit(p) for p in runs]
    pairs = []
    for seed in (13, 14, 15):
        paths = [next(p for p in runs if p.name.startswith(f"{arm}-test-{seed}-"))
                 for arm in ("B6", "B6-NOTOOL")]
        configs = [yaml.safe_load((p / "config.resolved.yaml").read_text()) for p in paths]
        one, two = configs
        difference = {k: [one.get(k), two.get(k)] for k in one.keys() | two.keys() if one.get(k) != two.get(k)}
        assert set(difference) == {"id", "name", "tools"}
        assert {k: v for k, v in one["tools"].items() if k != "enabled"} == {
            k: v for k, v in two["tools"].items() if k != "enabled"}
        manifests = [json.loads((p / "manifest.json").read_text()) for p in paths]
        for key in ("model", "prompt_hashes", "split_hash", "seed", "decoding", "index_hash"):
            assert manifests[0][key] == manifests[1][key]
        pairs.append({"seed": seed, "matched_except_tools_enabled": True, "config_differences": difference})
    result = {"scope": "Audit mekanis trace historis; bukan penilaian kebenaran tool atau pemilihan konfigurasi test",
              "pairs": pairs, "runs": rows}
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(f"{len(rows)} run diaudit; pasangan seed 13-15 matched; tool correctness tetap null.")


if __name__ == "__main__":
    main()
